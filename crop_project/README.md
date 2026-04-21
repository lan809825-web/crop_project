# Nhận Diện Cây Lương Thực bằng Machine Learning

Hệ thống nhận diện **8 loại cây lương thực** từ ảnh lá/cây sử dụng Transfer Learning (MobileNetV2).

---

## Các loại cây nhận diện

| | Tên | Tiếng Anh | Thư mục |
|--|-----|-----------|---------|
| 🌾 | Lúa | Rice | `rice/` |
| 🌽 | Ngô | Corn | `corn/` |
| 🍠 | Khoai lang | Sweet Potato | `sweet_potato/` |
| 🌿 | Sắn | Cassava | `cassava/` |
| 🌾 | Lúa mì | Wheat | `wheat/` |
| 🫘 | Đậu nành | Soybean | `soybean/` |
| 🥔 | Khoai tây | Potato | `potato/` |
| 🎋 | Mía | Sugarcane | `sugarcane/` |

---

## Cài đặt nhanh

```bash
# 1. Giải nén và vào thư mục
cd crop_project

# 2. Tạo môi trường ảo
python -m venv venv
venv\Scripts\activate       # Windows
source venv/bin/activate    # Mac/Linux

# 3. Cài đặt tự động (bao gồm kiểm tra)
python setup.py
```

---

## Sử dụng

### Chuẩn bị dữ liệu

```bash
# Cách 1: Tải từ Kaggle tự động (cần API key)
python -c "from utils.dataset import download_kaggle; download_kaggle()"

# Cách 2: Đặt ảnh thủ công
# Tạo cấu trúc: data/raw/<tên_cây>/<ảnh.jpg>
# rồi chạy:
python -c "from utils.dataset import prepare_dataset; prepare_dataset()"
```

### Huấn luyện

```bash
# Mặc định (MobileNetV2)
python train.py

# Xem các backbone khác
python train.py --list-backbones

# Dùng EfficientNetB3 (chính xác hơn)
python train.py --backbone efficientnetb3

# Tuỳ chỉnh đầy đủ
python train.py --backbone mobilenetv2 --epochs-frozen 15 --epochs-fine 20 --batch 32
```

### Dự đoán

```bash
# 1 ảnh
python predict.py --image leaf.jpg

# Dùng TTA (chính xác hơn)
python predict.py --image leaf.jpg --tta

# Xem Grad-CAM (model đang nhìn vào đâu)
python predict.py --image leaf.jpg --gradcam

# Hàng loạt
python predict.py --folder data/test/rice
```

### Đánh giá mô hình

```bash
python evaluate.py
```

### Web demo

```bash
streamlit run app.py
# Mở trình duyệt: http://localhost:8501
```

---

## Cấu trúc thư mục

```
crop_project/
├── config.py                   # Cấu hình trung tâm
├── train.py                    # Script huấn luyện
├── predict.py                  # Script dự đoán
├── evaluate.py                 # Script đánh giá
├── app.py                      # Web demo Streamlit
├── setup.py                    # Cài đặt dự án
├── requirements.txt
│
├── utils/
│   ├── dataset.py              # Tải & chia dataset
│   ├── model.py                # Xây dựng mô hình
│   ├── augmentation.py         # Mixup, CutMix, TTA
│   ├── evaluate.py             # Đánh giá, Grad-CAM
│   └── predict_utils.py        # Tiện ích dự đoán
│
├── data/
│   ├── raw/                    # Ảnh gốc (đặt vào đây trước)
│   │   ├── rice/
│   │   ├── corn/
│   │   └── ...
│   ├── train/                  # Tự động tạo (70%)
│   ├── val/                    # Tự động tạo (15%)
│   └── test/                   # Tự động tạo (15%)
│
├── models/
│   ├── crop_classifier_best.h5
│   ├── crop_classifier_last.h5
│   ├── training_history.json
│   ├── training_history.png
│   ├── confusion_matrix.png
│   └── eval_results.json
│
├── notebooks/
│   ├── 01_explore_data.ipynb
│   └── 02_train_and_evaluate.ipynb
│
└── logs/                       # TensorBoard logs
```

---

## Kết quả kỳ vọng

| Backbone | Accuracy | Thời gian train |
|----------|----------|-----------------|
| MobileNetV2 | ~90–93% | ~30 phút (CPU) |
| EfficientNetB0 | ~92–95% | ~45 phút (CPU) |
| EfficientNetB3 | ~94–97% | ~60 phút (CPU) |

---

## Cải thiện độ chính xác

1. **Tăng dữ liệu**: Thêm ảnh cho các class ít ảnh
2. **Backbone mạnh hơn**: `python train.py --backbone efficientnetb3`
3. **TTA khi predict**: `python predict.py --image leaf.jpg --tta`
4. **Xem Grad-CAM**: Hiểu model đang nhìn vào đâu, từ đó cải thiện data
