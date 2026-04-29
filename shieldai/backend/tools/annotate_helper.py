"""
Pre-label store footage frames with pose keypoints.
Output JSON is ready to import into Roboflow or LabelStudio.

Usage:
    python tools/annotate_helper.py --video store_cam01.mp4 --out shoplifting_dataset/raw --rate 3
"""
import cv2, json, os, argparse
from ultralytics import YOLO

pose_model = YOLO("yolov8x-pose.pt")


def extract_and_prelabel(video_path: str, output_dir: str, sample_rate: int = 5):
    os.makedirs(f"{output_dir}/images", exist_ok=True)
    cap = cv2.VideoCapture(video_path)
    annotations = []
    frame_id = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if frame_id % sample_rate == 0:
            img_name = f"frame_{frame_id:06d}.jpg"
            cv2.imwrite(f"{output_dir}/images/{img_name}", frame)
            results = pose_model(frame)[0]
            for i, kpts in enumerate(results.keypoints.data):
                annotations.append({
                    "image": img_name,
                    "person_id": i,
                    "keypoints": kpts.tolist(),
                    "bbox": results.boxes.xyxy[i].tolist(),
                    "label": None
                })
        frame_id += 1

    out_path = f"{output_dir}/prelabeled.json"
    with open(out_path, "w") as f:
        json.dump(annotations, f, indent=2)
    print(f"Extracted {frame_id // sample_rate} frames → {out_path}")
    cap.release()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True)
    parser.add_argument("--out",   default="shoplifting_dataset/raw")
    parser.add_argument("--rate",  type=int, default=5)
    args = parser.parse_args()
    extract_and_prelabel(args.video, args.out, args.rate)
