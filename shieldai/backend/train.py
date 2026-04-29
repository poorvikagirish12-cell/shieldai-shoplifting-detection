"""
ShieldAI — YOLOv8 Pose Model Training Script
Run: python train.py
"""
from ultralytics import YOLO


def train_shoplifting_model():
    model = YOLO("yolov8x-pose.pt")  # pretrained base

    results = model.train(
        data="shoplifting_dataset/dataset.yaml",
        epochs=100,
        imgsz=640,
        batch=16,
        patience=20,
        device=0,           # use 'cpu' if no GPU
        workers=4,
        lr0=0.001,
        lrf=0.01,
        warmup_epochs=5,
        augment=True,
        degrees=10.0,
        flipud=0.0,
        fliplr=0.5,
        mosaic=0.8,
        mixup=0.1,
        copy_paste=0.1,
        hsv_h=0.015,
        hsv_s=0.5,
        hsv_v=0.3,
        project="runs/shieldai",
        name="shoplifting-v1",
        save=True,
        save_period=10,
    )

    print(f"\n=== Training Complete ===")
    print(f"Best mAP50:   {results.results_dict['metrics/mAP50(B)']:.3f}")
    print(f"Best mAP50-95:{results.results_dict['metrics/mAP50-95(B)']:.3f}")
    print(f"Weights saved to: runs/shieldai/shoplifting-v1/weights/best.pt")
    return results


def evaluate_model():
    model = YOLO("runs/shieldai/shoplifting-v1/weights/best.pt")
    metrics = model.val(data="shoplifting_dataset/dataset.yaml")
    print(f"""
=== ShieldAI Model Evaluation ===
mAP50:       {metrics.box.map50:.3f}   (target: >0.80)
mAP50-95:    {metrics.box.map:.3f}    (target: >0.60)
Precision:   {metrics.box.mp:.3f}     (target: >0.85)
Recall:      {metrics.box.mr:.3f}     (target: >0.80)
Pose mAP50:  {metrics.pose.map50:.3f} (target: >0.75)

Tip: If precision is low → raise CONFIDENCE_THRESHOLD in inference.py
     If recall is low   → collect more training data or lower threshold
    """)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "eval":
        evaluate_model()
    else:
        train_shoplifting_model()
