# Raspberry Pi 4 & Jetson Nano Deployment (Dec)

Copy this entire `raspberry_pi_jetson_nano_dec` folder to your Raspberry Pi 4 or Jetson Nano, then `cd raspberry_pi_jetson_nano_dec`.

## 1. 1-Stage (1-Dataset `kueranan` 4-Class — Fastest)
```bash
python scripts/detect_and_classify.py --source 0 --yolo_model models/yolo11n_kueranan_4class.pt --classifier detector
```

## 2. 2-Stage (3-Dataset 1-Class Detector + Random Forest / SVM)
```bash
# Lighter for Raspberry Pi 4 (RF: 6.48 MB)
python scripts/detect_and_classify.py --source 0 --yolo_model models/yolo11n_3ds_1class_10ep.pt --classifier rf

# Or 50-epoch merged detector
python scripts/detect_and_classify.py --source 0 --yolo_model models/yolo11n_merged_1class_50ep.pt --classifier rf
```

## Files Included
- `scripts/detect_and_classify.py` — Unified inference script (webcam `0`, video, image, or folder)
- `models/yolo11n_kueranan_4class.pt` — 1-dataset 4-class YOLO11n (`5.21 MB`)
- `models/yolo11n_3ds_1class_10ep.pt` — 3-dataset 1-class YOLO11n (`5.20 MB`)
- `models/yolo11n_merged_1class_50ep.pt` — Merged 1-class 50-epoch YOLO11n (`5.21 MB`)
- `models/mobilenetv2_best.pth` — 4-class MobileNetV2 Stage 2 weights (`8.74 MB`)
- `models/rf_classifier.pkl` — Random Forest Stage 2 (`6.48 MB`)
- `models/svm_classifier.pkl` — SVM Stage 2 (`131.77 MB`)
- `models/classifier_classes.txt` — `fiber`, `film`, `fragment`, `pallet`
