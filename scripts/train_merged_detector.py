"""Train the one-class detector on the three merged particle datasets."""

from pathlib import Path
from ultralytics import YOLO


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "merged_three_dataset" / "data.yaml"
OUTPUT = ROOT / "models" / "yolov11"
RUN_NAME = "three_dataset_microplastic_detector_10ep_clean"


def main():
    if not DATA.is_file():
        raise FileNotFoundError(
            f"{DATA} not found. Run scripts/merge_three_datasets.py first."
        )

    model = YOLO(str(ROOT / "yolo11n.pt"))
    model.train(
        data=str(DATA),
        epochs=10,
        imgsz=640,
        batch=16,
        project=str(OUTPUT),
        name=RUN_NAME,
        device="0",
        patience=5,
        save=True,
        exist_ok=True,
        single_cls=False,
    )

    best = OUTPUT / RUN_NAME / "weights" / "best.pt"
    print(f"\nTraining complete. Best weights: {best}")


if __name__ == "__main__":
    main()

