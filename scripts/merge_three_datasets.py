"""Merge Kaggle, Kueranan, and Roboflow images for one-class detection.

All three sources have particle boxes, but only Kueranan has subtype labels.
For the detector, every box is therefore mapped to class 0 (microplastic).
Roboflow's four-point polygons are converted to axis-aligned YOLO boxes.
"""

from collections import Counter
from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "merged_three_dataset"
SOURCES = [ROOT / "kaggle(microplastic)", ROOT / "kueranan", ROOT / "roboflow_in_water"]
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}


def source_split_dir(source: Path, split: str):
    candidates = {"train": ["train"], "val": ["valid", "val"], "test": ["test"]}[split]
    for candidate in candidates:
        image_dir = source / candidate / "images"
        label_dir = source / candidate / "labels"
        if image_dir.is_dir() and label_dir.is_dir():
            return candidate, image_dir, label_dir
    return None


def to_detection_box(line: str, source: Path):
    fields = line.split()
    if len(fields) < 5:
        return None, False
    try:
        values = [float(value) for value in fields]
    except ValueError:
        return None, False

    # Standard YOLO HBB: class, center-x, center-y, width, height.
    if len(values) == 5:
        _, cx, cy, width, height = values
    # YOLO OBB/polygon: class followed by x/y pairs. Convert to an HBB.
    elif len(values) >= 7 and (len(values) - 1) % 2 == 0:
        coords = values[1:]
        # Some source polygons extend a few pixels beyond the image edge.
        # YOLO requires normalized coordinates within [0, 1], so clamp before
        # deriving the enclosing detection box.
        xs = [min(1.0, max(0.0, x)) for x in coords[0::2]]
        ys = [min(1.0, max(0.0, y)) for y in coords[1::2]]
        x_min, x_max = min(xs), max(xs)
        y_min, y_max = min(ys), max(ys)
        cx, cy = (x_min + x_max) / 2, (y_min + y_max) / 2
        width, height = x_max - x_min, y_max - y_min
        return f"0 {cx:.8f} {cy:.8f} {width:.8f} {height:.8f}", True
    else:
        return None, False

    return f"0 {cx:.8f} {cy:.8f} {width:.8f} {height:.8f}", False


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"{OUTPUT} already exists; move it aside before rebuilding.")

    counts = {split: Counter() for split in ("train", "val", "test")}
    for split in counts:
        (OUTPUT / split / "images").mkdir(parents=True, exist_ok=True)
        (OUTPUT / split / "labels").mkdir(parents=True, exist_ok=True)

    for source in SOURCES:
        if not source.is_dir():
            raise FileNotFoundError(f"Dataset folder not found: {source}")

        for split in counts:
            found = source_split_dir(source, split)
            if not found:
                continue
            source_split, image_dir, label_dir = found
            for image_path in sorted(image_dir.iterdir()):
                if image_path.suffix.lower() not in IMAGE_EXTENSIONS:
                    continue
                label_path = label_dir / f"{image_path.stem}.txt"
                lines = label_path.read_text().splitlines() if label_path.exists() else []
                converted, obb_count = [], 0
                for line in lines:
                    box_line, was_obb = to_detection_box(line, source)
                    if box_line is not None:
                        converted.append(box_line)
                        obb_count += int(was_obb)

                stem = f"{source.name}_{image_path.stem}"
                shutil.copy2(image_path, OUTPUT / split / "images" / f"{stem}{image_path.suffix.lower()}")
                (OUTPUT / split / "labels" / f"{stem}.txt").write_text(
                    "\n".join(converted) + ("\n" if converted else "")
                )
                counts[split][f"{source.name}_images"] += 1
                counts[split][f"{source.name}_boxes"] += len(converted)
                counts[split]["obb_boxes_converted"] += obb_count

    names = ["microplastic"]
    yaml = (
        f"path: {OUTPUT.as_posix()}\n"
        "train: train/images\n"
        "val: val/images\n"
        "test: test/images\n\n"
        "nc: 1\n"
        f"names: {names!r}\n"
    )
    (OUTPUT / "data.yaml").write_text(yaml)
    print(f"Merged detector dataset: {OUTPUT}")
    for split, count in counts.items():
        print(f"{split}: {dict(count)}")


if __name__ == "__main__":
    main()
