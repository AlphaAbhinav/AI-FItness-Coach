# extract_features.py
from ultralytics import YOLO
import cv2

model = YOLO('yolov8n-pose.pt')  # Pretrained pose model

def extract_keypoints_yolo(image_path):
    results = model(image_path)
    keypoints = results[0].keypoints
    if keypoints is not None:
        coords = keypoints.xy[0].cpu().numpy().flatten().tolist()
        return coords
    return None


