import cv2

class Camera:
    def __init__(self, device_index=0, show_window=True):
        self.cap = cv2.VideoCapture(device_index)
        self.show_window = show_window

        if not self.cap.isOpened():
            raise RuntimeError("Could not open webcam.")

    def get_frame(self, overlay_text=None):
        """
        Capture frame and optionally overlay text
        overlay_text: list of strings to draw on frame
        """
        ret, frame = self.cap.read()
        if not ret:
            raise RuntimeError("Failed to capture frame.")

        if self.show_window:
            # Draw overlay text
            if overlay_text:
                for idx, text in enumerate(overlay_text):
                    cv2.putText(
                        frame,
                        text,
                        (10, 30 + idx*30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 255, 0),
                        2
                    )

            cv2.imshow("Project Noesis - Vision", frame)
            cv2.waitKey(1)

        return frame

    def release(self):
        self.cap.release()
        cv2.destroyAllWindows()