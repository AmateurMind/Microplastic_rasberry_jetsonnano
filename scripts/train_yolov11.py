import os
from pathlib import Path
from ultralytics import YOLO

def train_yolov11():
    model = YOLO("yolo11n.pt")

    root = Path(__file__).parent.parent
    data_yaml = str(root / "kueranan" / "data.yaml")

    if not os.path.exists(data_yaml):
        raise FileNotFoundError(
            f"{data_yaml} not found. Check the four-class kueranan dataset paths."
        )

    results = model.train(
        data=data_yaml,
        epochs=10,
        imgsz=640,
        batch=16,
        project=str(root / "models" / "yolov11"),
        name="kueranan_4class_10ep",
        device="0",
        patience=5,
        save=True,
        exist_ok=True,
        single_cls=False,
    )

    best = root / "models" / "yolov11" / "kueranan_4class_10ep" / "weights" / "best.pt"
    print(f"\nTraining complete. Best weights: {best}")
    print("Use this model in detect_and_classify.py with --yolo_model", best)

if __name__ == "__main__":
    train_yolov11()
