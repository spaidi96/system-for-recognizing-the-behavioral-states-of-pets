import cv2
import numpy as np
import threading
import time
from ultralytics import YOLO
from decision import DecisionModule

COLORS = {
    'angry':   (50,  50,  255),
    'happy':   (50,  255, 50),
    'relax': (255, 200, 50),
    'sad':     (255, 50,  200),
}

class VideoProcessor:
    def __init__(self, model_path: str = 'models/best.pt', conf: float = 0.3):
        self.model = YOLO(model_path)
        self.conf     = conf
        self.cap      = None
        self.source   = None
        self.lock     = threading.Lock()
        self.running  = False
        self.decision = DecisionModule()
        self._current_frame = None

    def set_source(self, source):
        """Встановлення джерела відео: 0 = камера, шлях = файл."""
        with self.lock:
            if self.cap:
                self.cap.release()
            self.source = source
            self.cap    = cv2.VideoCapture(source)
            self.decision.reset()
            self.running = True

    def stop(self):
        with self.lock:
            self.running = False
            if self.cap:
                self.cap.release()
                self.cap = None

    def _process_frame(self, frame):
        """Обробка одного кадру моделлю YOLO11."""
        results = self.model(frame, conf=self.conf, verbose=False)

        best_state = None
        best_conf  = 0.0

        for result in results:
            for box in result.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                conf       = float(box.conf[0])
                cls        = int(box.cls[0])
                class_name = self.model.names[cls]
                color      = COLORS.get(class_name, (255, 255, 255))

                # Bounding box
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)

                # Підпис
                label = f"{class_name} {conf:.2f}"
                (w, h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
                cv2.rectangle(frame, (x1, y1 - h - 10), (x1 + w + 10, y1), color, -1)
                cv2.putText(frame, label, (x1 + 5, y1 - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

                if conf > best_conf:
                    best_conf  = conf
                    best_state = class_name

        if best_state:
            old_command = self.decision.current_command
            self.decision.update(best_state, best_conf)

            if self.decision.current_command != old_command:
                timestamp = time.strftime("%H:%M:%S")
                print(f"[{timestamp}] Стан: {best_state.upper()} "
                      f"(впевненість: {best_conf:.2f}) → "
                      f"Команда: {self.decision.current_command}")

        return frame

    def generate_frames(self):
        """Генератор кадрів для MJPEG-потоку."""
        while True:
            if not self.cap or not self.running:
                # Якщо джерело не підключено — порожній кадр
                blank = np.zeros((480, 640, 3), dtype=np.uint8)
                cv2.putText(blank, 'Очікування відео...', (150, 240),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                _, buffer = cv2.imencode('.jpg', blank)
                yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n'
                       + buffer.tobytes() + b'\r\n')
                continue

            with self.lock:
                ret, frame = self.cap.read()

            if not ret:
                # Кінець файлу — перемотуємо на початок
                with self.lock:
                    self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue

            frame = self._process_frame(frame)

            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n'
                   + buffer.tobytes() + b'\r\n')
