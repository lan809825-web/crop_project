"""
utils/dataset.py
================
Chuẩn bị, chia và tải dataset.

Cách dùng:
    from utils.dataset import prepare_dataset, create_generators
    prepare_dataset()          # Chia raw → train/val/test
    train_gen, val_gen, test_gen = create_generators()
"""

import os
import shutil
import random
from pathlib import Path

import numpy as np
from tqdm import tqdm
from tensorflow.keras.preprocessing.image import ImageDataGenerator

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    RAW_DIR, TRAIN_DIR, VAL_DIR, TEST_DIR,
    CLASSES, TRAIN_RATIO, VAL_RATIO, RANDOM_SEED,
    IMG_SIZE, BATCH_SIZE,
)

SUPPORTED_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".JPG", ".JPEG", ".PNG"}


# ── Tạo thư mục ───────────────────────────────────────────
def _make_dirs():
    for split in [TRAIN_DIR, VAL_DIR, TEST_DIR]:
        for cls in CLASSES:
            (split / cls).mkdir(parents=True, exist_ok=True)


# -- Dataset stats ------------------------------------------
def dataset_stats(verbose=True):
    """Returns a dict of image counts per class and split."""
    stats = {}
    for split_name, split_dir in [("train", TRAIN_DIR), ("val", VAL_DIR), ("test", TEST_DIR)]:
        stats[split_name] = {}
        for cls in CLASSES:
            path = split_dir / cls
            count = len([f for f in path.glob("*") if f.suffix in SUPPORTED_EXTS]) if path.exists() else 0
            stats[split_name][cls] = count

    if verbose:
        from config import CLASS_INFO
        print(f"\n{'Class':<18} {'Train':>6} {'Val':>6} {'Test':>6} {'Total':>6}")
        print("-" * 48)
        for cls in CLASSES:
            en_name = CLASS_INFO[cls]["en"]
            tr = stats["train"].get(cls, 0)
            va = stats["val"].get(cls, 0)
            te = stats["test"].get(cls, 0)
            print(f"{en_name:<18} {tr:>6} {va:>6} {te:>6} {tr+va+te:>6}")
        total = sum(sum(v.values()) for v in stats.values())
        print(f"\n  Total: {total:,} images")
    return stats


# ── Chia dataset ──────────────────────────────────────────
def prepare_dataset(raw_dir=None, seed=RANDOM_SEED, overwrite=False):
    """
    Chia ảnh từ raw_dir thành train/val/test.

    Cấu trúc raw_dir cần có:
        data/raw/
        ├── rice/
        ├── corn/
        └── ...
    """
    src_dir = Path(raw_dir) if raw_dir else RAW_DIR
    random.seed(seed)
    
    if overwrite:
        print("Cleaning old data...")
        for d in [TRAIN_DIR, VAL_DIR, TEST_DIR]:
            if d.exists():
                shutil.rmtree(d)
                
    _make_dirs()

    print("Splitting dataset with Smart-Balance strategy...")
    from config import SYNTHETIC_DIR

    for cls in CLASSES:
        # Chuẩn hóa tên class để so khớp
        cls_norm = cls.lower().replace("_", " ")
        
        # ── 1. Tìm ảnh từ RAW ──
        relevant_raw_dirs = []
        for d in src_dir.iterdir():
            if not d.is_dir(): continue
            d_name_norm = d.name.lower().replace("___", " ").replace("_", " ")
            if d_name_norm == cls_norm or (cls_norm in d_name_norm and "___" in d.name) or d.name.lower() == cls.lower():
                relevant_raw_dirs.append(d)

        # Fallback search
        if not relevant_raw_dirs:
            relevant_raw_dirs = [d for d in src_dir.iterdir() if d.is_dir() and cls_norm in d.name.lower()]
        
        raw_imgs = []
        for d in relevant_raw_dirs:
            raw_imgs.extend([f for f in d.iterdir() if f.suffix in SUPPORTED_EXTS])

        # ── 2. Tìm ảnh từ SYNTHETIC ──
        syn_imgs = []
        syn_cls_dir = SYNTHETIC_DIR / cls
        if syn_cls_dir.exists():
            syn_imgs = [f for f in syn_cls_dir.iterdir() if f.suffix in SUPPORTED_EXTS]

        imgs = raw_imgs + syn_imgs
            
        if not imgs:
            print(f"  Warning: {cls}: no suitable images found")
            continue

        # ── 3. Phân loại & Ưu tiên (Product/Tuber) ──
        product_keywords = ["product", "tuber", "_dl_", "reference", "synthetic"]
        product_imgs = [f for f in imgs if any(kw in f.name.lower() for kw in product_keywords)]
        other_imgs = [f for f in imgs if f not in product_imgs]
        
        random.shuffle(product_imgs)
        random.shuffle(other_imgs)
        
        # ── 4. Cân bằng thông minh (Smart-Balance) ──
        TARGET_COUNT = 1500
        
        if len(product_imgs) + len(other_imgs) > TARGET_COUNT:
            # Ưu tiên giữ lại TOÀN BỘ ảnh product/tuber, chỉ bớt ảnh khác
            remaining_slots = TARGET_COUNT - len(product_imgs)
            other_imgs = other_imgs[:max(remaining_slots, 0)]
            final_imgs = product_imgs + other_imgs
        else:
            # Nếu thiếu, nhân bản lên cho đủ TARGET_COUNT (Oversampling)
            all_available = product_imgs + other_imgs
            multiplier = (TARGET_COUNT // len(all_available)) + 1
            final_imgs = (all_available * multiplier)[:TARGET_COUNT]
        
        random.shuffle(final_imgs)
        print(f"  Class {cls}: {len(product_imgs)} products + {len(other_imgs)} others -> Total {len(final_imgs)}")

        n = len(final_imgs)
        imgs = final_imgs

        n = len(imgs)
        n_train = int(n * TRAIN_RATIO)
        n_val   = int(n * VAL_RATIO)

        splits = {
            TRAIN_DIR: imgs[:n_train],
            VAL_DIR:   imgs[n_train:n_train + n_val],
            TEST_DIR:  imgs[n_train + n_val:],
        }
        for dest, files in splits.items():
            for i, f in enumerate(tqdm(files, desc=f"  {cls}/{dest.name}", leave=False)):
                # Đổi tên file để tránh trùng khi oversampling
                dst = dest / cls / f"{i}_{f.name}" 
                if not dst.exists() or overwrite:
                    shutil.copy2(f, dst)

    print("Dataset splitting complete!")
    dataset_stats()
    return True


# ── Data generators ───────────────────────────────────────
def create_generators(backbone_name="mobilenetv2", augment=True):
    """
    Tạo ImageDataGenerator cho train / val / test.

    Args:
        backbone_name: tên backbone để lấy hàm preprocess_input và size
        augment: có dùng augmentation hay không

    Returns:
        train_gen, val_gen, test_gen
    """
    from utils.model import BACKBONES
    
    bname = backbone_name.lower()
    if bname not in BACKBONES:
        bname = "mobilenetv2" # Default phòng hờ
        
    info = BACKBONES[bname]
    h, w = info["size"]
    prep_fn = info.get("prep")

    # Lưu ý: Nếu có prep_fn, ta KHÔNG dùng rescale=1/255 vì prep_fn sẽ tự lo.
    # Thường EfficientNet trong TF 2.x có sẵn Rescaling layer, 
    # nhưng MobileNetV2 cần map [0,255] -> [-1,1].
    
    if augment:
        train_datagen = ImageDataGenerator(
            preprocessing_function=prep_fn,
            rotation_range=50,          # Tăng từ 40 -> 50 cho các góc chụp nghiêng ngoài đồng
            width_shift_range=0.3,      # Tăng từ 0.2 -> 0.3
            height_shift_range=0.3,
            shear_range=0.2,            # Tăng từ 0.15 -> 0.2
            zoom_range=0.35,            # Tăng từ 0.25 -> 0.35 cho các ảnh chụp xa
            horizontal_flip=True,
            vertical_flip=True,
            brightness_range=[0.5, 1.5], # Dải sáng rộng hơn cho nắng gắt/bóng râm
            channel_shift_range=30.0,    # Tăng độ lệch kênh màu cho các bộ cảm biến khác nhau
            fill_mode="nearest",
        )
    else:
        train_datagen = ImageDataGenerator(preprocessing_function=prep_fn)

    val_test_datagen = ImageDataGenerator(preprocessing_function=prep_fn)

    common = dict(
        target_size=(h, w),
        batch_size=BATCH_SIZE,
        class_mode="categorical",
        classes=CLASSES,
    )

    train_gen = train_datagen.flow_from_directory(
        TRAIN_DIR, shuffle=True, **common
    )
    val_gen = val_test_datagen.flow_from_directory(
        VAL_DIR, shuffle=False, **common
    )
    test_gen = val_test_datagen.flow_from_directory(
        TEST_DIR, shuffle=False, **common
    )

    return train_gen, val_gen, test_gen


# ── Class weights ─────────────────────────────────────────
def get_class_weights(train_gen):
    """Tính class weights để xử lý mất cân bằng dữ liệu."""
    from sklearn.utils.class_weight import compute_class_weight
    weights = compute_class_weight(
        class_weight="balanced",
        classes=np.unique(train_gen.classes),
        y=train_gen.classes,
    )
    return dict(enumerate(weights))


# ── Download từ Kaggle ────────────────────────────────────
def download_kaggle(dataset=None):
    """Tải dataset từ Kaggle API."""
    from config import KAGGLE_DATASET
    ds = dataset or KAGGLE_DATASET
    try:
        import kaggle
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        print(f"📥 Đang tải: {ds}")
        kaggle.api.dataset_download_files(ds, path=str(RAW_DIR), unzip=True)
        print("✅ Tải xong!")
        return True
    except ImportError:
        print("❌ Chưa cài kaggle: pip install kaggle")
    except Exception as e:
        print(f"❌ Lỗi Kaggle: {e}")
        _print_manual_guide()
    return False


def _print_manual_guide():
    print("\n📖 Tải thủ công:")
    print("  1. Vào: https://www.kaggle.com/datasets/mdwaquarazam/agricultural-crops-image-collection")
    print("  2. Download → Giải nén vào: data/raw/")
    print("  3. Đổi tên thư mục thành: rice, corn, sweet_potato, ...")
