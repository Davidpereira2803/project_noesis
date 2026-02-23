import cv2
import numpy as np
from noesis.world.schema import Perception
from .yolo_detector import detect_objects
from .tracker import EntityTracker
import os

_prev_gray_frame = None

# Load Haar cascade for face detection
cascade_path = os.path.join(os.path.dirname(__file__), "haarcascades", "haarcascade_frontalface_default.xml")
face_cascade = cv2.CascadeClassifier(cascade_path)

# Initialize trackers for people and objects
person_tracker = EntityTracker()
object_tracker = EntityTracker()


def analyze_frame(frame):
    """
    Convert webcam frame into structured Perception.
    Detects environment brightness, motion, faces, objects, and assigns unique IDs.
    """
    global _prev_gray_frame

    # 1️⃣ Convert to grayscale for motion and face detection
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    avg_brightness = gray.mean()

    # 2️⃣ Environment detection
    environment = "dark environment" if avg_brightness < 50 else "lit environment"

    # 3️⃣ Motion detection
    motion_detected = False
    if _prev_gray_frame is not None:
        diff = cv2.absdiff(gray, _prev_gray_frame)
        _, thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
        motion_pixels = np.count_nonzero(thresh)
        if motion_pixels > 500:
            motion_detected = True
    _prev_gray_frame = gray.copy()

    # 4️⃣ Face detection
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )

    # Convert faces to detection dicts
    person_detections = [{"label": "person", "bbox": tuple(face)} for face in faces]
    tracked_people = person_tracker.update(person_detections)

    # 5️⃣ Object detection with bounding boxes
    object_detections = detect_objects(frame)  # now returns dicts with bbox
    tracked_objects = object_tracker.update(object_detections)

    # 6️⃣ Build perception with IDs
    perception = Perception(
        objects=[f"{obj['label']}:{obj['id']}" for obj in tracked_objects],
        people=[f"{p['label']}:{p['id']}" for p in tracked_people],
        speech="",
        environment_description=environment
    )
    perception.motion_detected = motion_detected

    return perception, tracked_people, tracked_objects