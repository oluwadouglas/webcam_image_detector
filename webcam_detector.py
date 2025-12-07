# webcam_detector.py
import os
import time
from datetime import datetime
import cv2
import pandas as pd
from ultralytics import YOLO

# --------- CONFIG ----------
OUTPUT_DIR = "captures"
CSV_PATH = os.path.join(OUTPUT_DIR, "captures.csv")
MODEL_NAME = "yolov8n.pt"  # tiny model, fast on laptops
CONF_THRESH = 0.35  # detection confidence threshold
CAP_DEVICE = 0  # default webcam index
MAX_DETECTIONS_TO_SAVE = 1  # if multiple detections, save top N by confidence
# ---------------------------

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Prepare CSV: create if not exists
if not os.path.exists(CSV_PATH):
	df = pd.DataFrame(columns=["timestamp", "label", "confidence", "x1", "y1", "x2", "y2",
							   "image_path"])
	df.to_csv(CSV_PATH, index=False)


def _get_conf(det):
	try:
		return float(det.conf[0])
	except Exception:
		try:
			return float(det.conf)
		except Exception:
			try:
				return float(det.conf.item())
			except Exception:
				return 0.0


def _get_cls(det):
	try:
		return int(det.cls[0])
	except Exception:
		try:
			return int(det.cls)
		except Exception:
			try:
				return int(det.cls.item())
			except Exception:
				return -1


def _get_xyxy(det):
	# Attempt several ways to extract xyxy ints from det.xyxy
	try:
		vals = det.xyxy[0]
	except Exception:
		vals = det.xyxy
	try:
		# tensor -> list
		vals = [int(v) for v in vals]
	except Exception:
		try:
			vals = [int(v.item()) for v in vals]
		except Exception:
			# fallback: iterate and cast
			vals = [int(float(v)) for v in vals]
	return vals


def main():
    # Load model (will download if missing)
    model = YOLO(MODEL_NAME)

    # Open webcam
    cap = cv2.VideoCapture(CAP_DEVICE)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open webcam (index {CAP_DEVICE}).")

    print("=" * 60)
    print("WebCam Detector - Running")
    print("=" * 60)
    print("Controls: Enter 'c' to capture top detection, 'q' to quit")
    print("=" * 60)

    frame_count = 0
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed reading frame from webcam. Exiting.")
                break

            frame_count += 1

            # Run detection (returns list of results for batch; single image -> index 0)
            results = model(frame, imgsz=640, conf=CONF_THRESH, verbose=False)
            r = results[0]  # first (and only) batch result

            # Draw detections on frame
            detected_objects = []
            for det in r.boxes:
                conf = _get_conf(det)
                if conf < CONF_THRESH:
                    continue
                cls = _get_cls(det)
                label = getattr(model, "names", {}).get(cls, str(cls))
                x1, y1, x2, y2 = _get_xyxy(det)
                text = f"{label} {conf:.2f}"
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(frame, text, (x1, max(0, y1 - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                detected_objects.append({"label": label, "conf": conf, "bbox": (x1, y1, x2, y2)})

            # Print status every 30 frames
            if frame_count % 30 == 0:
                if detected_objects:
                    print(f"[Frame {frame_count}] {len(detected_objects)} object(s) detected:")
                    for obj in detected_objects:
                        print(f"  - {obj['label']}: {obj['conf']:.2f} confidence")
                else:
                    print(f"[Frame {frame_count}] No objects detected")

            # Try to display (may not work on all systems)
            try:
                cv2.imshow("WebCam Detector - Press C to capture, Q to quit", frame)
            except Exception:
                pass

            # Non-blocking key check
            key = cv2.waitKey(1) & 0xFF

            if key == ord('q') or key == ord('Q'):
                print("\nQuitting...")
                break

            if key == ord('c') or key == ord('C'):
                print("\n>>> CAPTURE TRIGGERED <<<")
                if not detected_objects:
                    print("No detections to capture.")
                    continue

                # sort and take top N
                detected_objects.sort(key=lambda x: x["conf"], reverse=True)
                to_save = detected_objects[:MAX_DETECTIONS_TO_SAVE]
                rows = []
                for i, b in enumerate(to_save):
                    x1, y1, x2, y2 = b["bbox"]
                    # Safeguard crop bounds
                    h, w = frame.shape[:2]
                    x1, y1 = max(0, x1), max(0, y1)
                    x2, y2 = min(w - 1, x2), min(h - 1, y2)
                    if x2 <= x1 or y2 <= y1:
                        print(f"  Skipping invalid bbox {x1,y1,x2,y2}")
                        continue
                    crop = frame[y1:y2, x1:x2].copy()
                    timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%S%f")[:-3]  # ms precision
                    filename = f"{timestamp}_{b['label']}_{i}.jpg".replace(" ", "_")
                    path = os.path.join(OUTPUT_DIR, filename)
                    cv2.imwrite(path, crop)
                    rows.append({
                        "timestamp": datetime.utcnow().isoformat(),
                        "label": b["label"],
                        "confidence": round(b["conf"], 4),
                        "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                        "image_path": path
                    })
                    print(f"  ✓ Saved: {path} (label={b['label']}, conf={b['conf']:.2f})")

                if rows:
                    # Append rows to CSV
                    df_new = pd.DataFrame(rows)
                    df_existing = pd.read_csv(CSV_PATH)
                    df_out = pd.concat([df_existing, df_new], ignore_index=True)
                    df_out.to_csv(CSV_PATH, index=False)
                    print(f"  ✓ Logged {len(rows)} detection(s) to {CSV_PATH}")
                print()

    finally:
        cap.release()
        try:
            cv2.destroyAllWindows()
        except Exception:
            pass
        print("=" * 60)
        print("Detector stopped")
        print("=" * 60)
if __name__ == '__main__':
	main()