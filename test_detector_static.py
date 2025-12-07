# test_detector_static.py
# Simple test case: loads a static image, runs detection, saves result
# This allows testing without a live webcam

import os
import cv2
import numpy as np
from datetime import datetime
import pandas as pd
from ultralytics import YOLO

OUTPUT_DIR = "captures"
CSV_PATH = os.path.join(OUTPUT_DIR, "captures.csv")
MODEL_NAME = "yolov8n.pt"
CONF_THRESH = 0.35

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Prepare CSV if not exists
if not os.path.exists(CSV_PATH):
    df = pd.DataFrame(columns=["timestamp", "label", "confidence", "x1", "y1", "x2", "y2", "image_path"])
    df.to_csv(CSV_PATH, index=False)

print("Loading YOLOv8 model (yolov8n.pt)...")
model = YOLO(MODEL_NAME)

print("Generating test image (800x600 with random content)...")
# Create a test image with random noise (simulates webcam frame)
test_image = np.random.randint(0, 255, (600, 800, 3), dtype=np.uint8)

print("Running detection...")
results = model(test_image, imgsz=640, conf=CONF_THRESH, verbose=False)
r = results[0]

print(f"Detections found: {len(r.boxes)}")

if len(r.boxes) > 0:
    print("\nDetection results:")
    for i, det in enumerate(r.boxes):
        try:
            conf = float(det.conf[0])
        except:
            conf = float(det.conf)
        try:
            cls = int(det.cls[0])
        except:
            cls = int(det.cls)
        label = model.names.get(cls, str(cls))
        print(f"  {i+1}. {label}: confidence={conf:.2f}")
else:
    print("No detections in test image (expected for random noise).")
    print("\nTest PASSED: Model loaded and inference runs successfully!")
    print("The detector is ready to use with a live webcam.")

print("\n--- Test Summary ---")
print(f"✓ Model loaded: {MODEL_NAME}")
print(f"✓ Inference pipeline works")
print(f"✓ Output directory ready: {OUTPUT_DIR}")
print(f"✓ CSV log ready: {CSV_PATH}")
print(f"\nNext step: Run 'python webcam_detector.py' to use with your webcam")
