from ultralytics import YOLO

# Load model once
model = YOLO("yolov8n.pt")  # nano model (fastest)


def detect_objects(frame, confidence_threshold=0.5):
    """
    Runs YOLO detection on frame.
    Returns list of dicts:
    [
        {
            "label": str,
            "bbox": (x, y, w, h),
            "confidence": float
        },
        ...
    ]
    """
    results = model(frame, verbose=False)

    detections = []

    for r in results:
        for box in r.boxes:
            conf = float(box.conf[0])
            if conf < confidence_threshold:
                continue

            class_id = int(box.cls[0])
            label = model.names[class_id]

            x1, y1, x2, y2 = map(int, box.xyxy[0])
            w = x2 - x1
            h = y2 - y1

            detections.append({
                "label": label,
                "bbox": (x1, y1, w, h),
                "confidence": conf
            })

    return detections