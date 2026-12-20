import os
from pathlib import Path

os.environ.update(YOLO_AUTOINSTALL="false", YOLO_OFFLINE="true")
import torch
from ultralytics import YOLO


class Detector:
    def __init__(self, config):
        self.config = config
        torch.set_num_threads(config.cpu_threads)
        path = Path(__file__).resolve().parents[2] / config.model
        if not path.is_file():
            raise FileNotFoundError()
        self.model = YOLO(str(path))
        self.device = "cuda:0" if config.device == "auto" and torch.cuda.is_available() else "cpu"

    @torch.inference_mode()
    def detect(self, frame):
        result = self.model.predict(frame, classes=[0], device=self.device,
                                    imgsz=self.config.image_size, verbose=False,
                                    conf=self.config.confidence, iou=self.config.iou)[0]
        boxes = result.boxes.cpu().numpy()
        if result.orig_shape != frame.shape[:2] or (boxes.cls != 0).any():
            raise ValueError("Invalid model result")
        return boxes
