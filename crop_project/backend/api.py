import io
import sys
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form, Query
from fastapi.responses import JSONResponse, FileResponse

from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
import numpy as np

ROOT = Path(__file__).parent.parent # Lấy thư mục gốc (cha của backend)
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent)) # Thêm cả thư mục backend để tìm thấy config.py

from config import BEST_MODEL_PATH, CLASSES, CROP_DETAILS, IMG_SIZE, USE_CLAHE, USE_DENOISE, HISTORY_DIR, SUPABASE_URL, SUPABASE_KEY, USE_SUPABASE
import uvicorn
import cv2
import uuid
import json
import time
from PIL import ImageEnhance
import os

# ── Khởi tạo Supabase ──
supabase = None
if USE_SUPABASE:
    try:
        from supabase import create_client
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        print("Supabase connected successfully!")
    except Exception as e:
        print(f"Error connecting to Supabase: {e}")

app = FastAPI(title="Crop AI Premium")

# ── Biến lưu mô hình AI ──
model = None
preprocess_fn = None

@app.on_event("startup")
def load_model_on_startup():
    global model, preprocess_fn
    print("Loading AI Model...")
    try:
        from tensorflow.keras.models import load_model
        from utils.model import BACKBONES
        
        # Tải mô hình
        model = load_model(str(BEST_MODEL_PATH))
        
        # Tự động xác định hàm tiền xử lý (mặc định mobilenetv2 nếu không tìm thấy)
        backbone_name = "mobilenetv2"
        for bname in BACKBONES:
            if bname in model.name.lower():
                backbone_name = bname
                break
        
        preprocess_fn = BACKBONES[backbone_name]["prep"]
        print(f"Model loaded successfully! Detected Backbone: {backbone_name.upper()}")
    except Exception as e:
        print(f"Error loading model: {e}")

import base64
import tensorflow as tf
import matplotlib.cm as cm

def make_gradcam_heatmap(img_array, model, last_conv_layer_name=None):
    # Lấy base model (thường là layer thứ 1 hoặc thứ 2 tùy kiến trúc)
    base_model = None
    for layer in model.layers:
        if hasattr(layer, 'layers'): # Đây là nested model (backbone)
            base_model = layer
            break
    
    if base_model is None:
        base_model = model

    if last_conv_layer_name is None:
        # Tự động tìm lớp Convolutional cuối cùng hoặc lớp có output 4D
        for layer in reversed(base_model.layers):
            try:
                # Kiểm tra shape của output
                shape = layer.output.shape
                if len(shape) == 4 and ("conv" in layer.name.lower() or "activation" in layer.name.lower()):
                    last_conv_layer_name = layer.name
                    break
            except:
                continue
    
    try:
        base_model_output = base_model.get_layer(last_conv_layer_name).output
        grad_model_base = tf.keras.models.Model(
            [base_model.inputs], [base_model_output, base_model.output]
        )
    except Exception as e:
        print(f"[GRAD-CAM ERROR] Layer {last_conv_layer_name} not found. Fallback to last layer.")
        base_model_output = base_model.layers[-1].output
        grad_model_base = tf.keras.models.Model(
            [base_model.inputs], [base_model_output, base_model.output]
        )
    
    with tf.GradientTape() as tape:
        conv_outputs, base_preds = grad_model_base(img_array)
        tape.watch(conv_outputs)
        
        x = base_preds
        for layer in model.layers[2:]:
            x = layer(x)
        preds = x
        
        top_pred_index = tf.argmax(preds[0])
        top_class_channel = preds[:, top_pred_index]
        
    grads = tape.gradient(top_class_channel, conv_outputs)
    pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
    
    conv_outputs = conv_outputs[0]
    heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
    heatmap = tf.squeeze(heatmap)
    heatmap = tf.maximum(heatmap, 0) / (tf.math.reduce_max(heatmap) + 1e-10)
    return heatmap.numpy()

def get_base64_heatmap(image, heatmap, alpha=0.5):
    jet = cm.get_cmap("jet")
    jet_colors = jet(np.arange(256))[:, :3]
    jet_heatmap = jet_colors[np.uint8(255 * heatmap)]
    
    jet_heatmap = tf.keras.utils.array_to_img(jet_heatmap)
    jet_heatmap = jet_heatmap.resize((image.width, image.height))
    jet_heatmap = tf.keras.utils.img_to_array(jet_heatmap)
    
    superimposed_img = jet_heatmap * alpha + np.array(image)
    superimposed_img = tf.keras.utils.array_to_img(superimposed_img)
    
    buf = io.BytesIO()
    superimposed_img.save(buf, format="JPEG")
    return base64.b64encode(buf.getvalue()).decode("utf-8"), superimposed_img

def apply_advanced_filters(pil_img):
    """
    Áp dụng CLAHE và Noise Reduction để xử lý ảnh chụp qua màn hình.
    """
    # Chuyển sang OpenCV format
    open_cv_image = np.array(pil_img)
    # RGB to BGR
    img = open_cv_image[:, :, ::-1].copy()
    
    # 1. Median Blur để khử nhiễu Moiré (vân sọc màn hình)
    if USE_DENOISE:
        img = cv2.medianBlur(img, 3)
        
    # 2. CLAHE để cân bằng độ sáng rực/lóa của màn hình
    if USE_CLAHE:
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        cl = clahe.apply(l)
        limg = cv2.merge((cl, a, b))
        img = cv2.cvtColor(limg, cv2.COLOR_LAB2BGR)
        
    # BGR to RGB
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    return Image.fromarray(img)

def prepare_image(pil_img):
    """Resize + nâng cao chất lượng + preprocess."""
    # Bước 1: Xử lý nhiễu/ánh sáng nếu mode advanced
    img_filtered = apply_advanced_filters(pil_img)
    
    # Bước 2: Resize
    img_resized = img_filtered.resize(IMG_SIZE)
    
    # Bước 3: Chuyển array và áp dụng hàm tiền xử lý chuẩn của model
    arr = np.array(img_resized, dtype=np.float32)
    
    # Rất quan trọng: preprocess_fn được load động từ backbone ở startup
    if preprocess_fn is not None:
        arr = preprocess_fn(arr)
    else:
        # Fallback nếu chưa load kịp
        arr = arr / 255.0
        
    return arr

def predict_with_tta(pil_img, model, n_augments=5):
    """
    TTA nâng cao: thêm biến thể độ sáng để thích nghi với độ chói màn hình.
    """
    augmented_images = []
    
    # 1. Ảnh gốc
    augmented_images.append(prepare_image(pil_img))
    
    # 2. Lật ngang
    augmented_images.append(prepare_image(pil_img.transpose(Image.FLIP_LEFT_RIGHT)))
    
    # 3. Tăng độ tương phản (để nhìn rõ vân củ sắn)
    enhancer = ImageEnhance.Contrast(pil_img)
    augmented_images.append(prepare_image(enhancer.enhance(1.3)))
    
    # 4. Giảm độ sáng (giảm lóa màn hình)
    br_enhancer = ImageEnhance.Brightness(pil_img)
    augmented_images.append(prepare_image(br_enhancer.enhance(0.8)))
    
    # 5. Xoay nhẹ
    augmented_images.append(prepare_image(pil_img.rotate(15)))
    
    batch = np.stack(augmented_images, axis=0)
    all_preds = model.predict(batch, verbose=0)
    
    # Lấy trung bình xác suất từ tất cả các góc nhìn
    avg_preds = np.mean(all_preds, axis=0)
    return avg_preds

def center_crop(pil_img, ratio=0.85):
    """
    Cắt giữ lại vùng trung tâm (0.85). 
    Tỉ lệ lớn hơn giúp nhận diện được các 'đống' củ sắn ở rìa ảnh.
    """
    w, h = pil_img.size
    new_w, new_h = int(w * ratio), int(h * ratio)
    left = (w - new_w) // 2
    top = (h - new_h) // 2
    return pil_img.crop((left, top, left + new_w, top + new_h))

# -- Endpoint API Nhận diện (Camera/Upload) --
@app.post("/predict")
async def predict(file: UploadFile = File(...), user_id: str = Form(None)):
    global model
    if model is None:
        return JSONResponse({"success": False, "error": "AI Model not loaded."})
        
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        
        # Bước 1: Center Crop (nhẹ nhàng)
        image_cropped = center_crop(image, ratio=0.85)

        # Bước 2: TTA nâng cao (Có CLAHE và đa dạng ánh sáng)
        avg_preds = predict_with_tta(image_cropped, model)

        # Bước 3: Log chi tiết top n để debug (Hỗ trợ xử lý nhầm sắn/khoai lang)
        sorted_indices = np.argsort(avg_preds)[::-1]
        print(f"\n[AI DEBUG] Prediction for {file.filename}:")
        for i in range(min(3, len(CLASSES))):
            idx = sorted_indices[i]
            print(f"  {i+1}. {CLASSES[idx]}: {avg_preds[idx]*100:.2f}%")
        
        max_idx = sorted_indices[0]
        max_prob = float(avg_preds[max_idx])
        pred_class = CLASSES[max_idx]

        # Sinh Heatmap Grad-CAM
        try:
            img_for_cam = prepare_image(image_cropped)
            img_for_cam = np.expand_dims(img_for_cam, axis=0)
            heatmap = make_gradcam_heatmap(img_for_cam, model)
            heatmap_b64, superimposed_img = get_base64_heatmap(image_cropped, heatmap)
        except Exception as e:
            print("GradCAM error:", e)
            heatmap_b64 = None
            superimposed_img = None

        # Lấy tên gốc của cây (ví dụ: 'corn_product' -> 'corn')
        base_crop_name = pred_class.split('_')[0]
        if pred_class.startswith("sweet_potato"):
            base_crop_name = "sweet_potato"
            
        details = CROP_DETAILS.get(base_crop_name, {}).copy()
        
        # Cập nhật vi_name lấy từ CLASS_INFO thay vì CROP_DETAILS để hiển thị "Bắp Ngô" thay vì "Ngô"
        from config import CLASS_INFO
        if pred_class in CLASS_INFO:
            details["vi"] = CLASS_INFO[pred_class]["vi"]
        
        if heatmap_b64:
            details["heatmap"] = f"data:image/jpeg;base64,{heatmap_b64}"
            
        # -- LƯU LỊCH SỬ --
        scan_id = str(uuid.uuid4())
        image_name = f"{scan_id}.jpg"
        
        # 1. Lưu ảnh gốc local (dự phòng)
        local_image_path = HISTORY_DIR / image_name
        image.save(local_image_path)
        
        image_url = f"/history/{image_name}"
        
        # 2. Upload lên Supabase nếu được kích hoạt
        if USE_SUPABASE and supabase:
            try:
                # Upload ảnh lên Storage (Bucket: 'scans')
                with open(local_image_path, 'rb') as f:
                    supabase.storage.from_('scans').upload(image_name, f.read())
                
                # Lấy URL công khai
                res = supabase.storage.from_('scans').get_public_url(image_name)
                image_url = res
                
                supabase.table('scan_history').insert({
                    "id": scan_id,
                    "prediction": pred_class,
                    "probability": max_prob,
                    "crop_name_vi": details["vi"],
                    "image_url": image_url,
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "user_id": user_id
                }).execute()
                print(f"Supabase sync completed for {scan_id} (User: {user_id})")
            except Exception as e:
                print(f"Supabase Sync Error: {e}")

        # 3. Lưu JSON local (dự phòng)
        history_data = {
            "id": scan_id,
            "prediction": pred_class,
            "probability": max_prob,
            "timestamp": time.time(),
            "time_str": time.strftime("%H:%M:%S", time.localtime()),
            "date_str": time.strftime("%d/%m/%Y", time.localtime()),
            "details": details,
            "image_url": image_url
        }
        
        with open(HISTORY_DIR / f"{scan_id}.json", "w", encoding="utf-8") as f:
            json.dump(history_data, f, ensure_ascii=False, indent=4)

        return JSONResponse({
            "success": True,
            "id": scan_id,
            "prediction": pred_class,
            "probability": max_prob,
            "details": details
        })
    except Exception as e:
        return JSONResponse({"success": False, "error": str(e)})
@app.post("/api/chat")
async def ai_chat(request: dict):
    query = request.get("query", "").lower()
    crop = request.get("crop", "rice").lower()
    
    # Logic tư vấn đơn giản dựa trên từ khóa
    response = "Tôi xin lỗi, tôi chưa rõ câu hỏi của bạn. Bạn có thể hỏi về cách bón phân, tưới nước hoặc thuốc trừ sâu cho loại cây này."
    
    if "phân" in query or "bón" in query:
        response = f"Đối với {crop}, bạn nên ưu tiên bón lót phân chuồng hoai mục và bón thúc đạm, kali vào giai đoạn cây con."
    elif "nước" in query or "tưới" in query:
        response = f"Bạn nên tưới nước vào sáng sớm hoặc chiều mát. Tránh tưới trực tiếp lên lá khi trời đang nắng gắt."
    elif "thuốc" in query or "trị" in query:
        response = f"Tùy vào loại sâu bệnh, bạn có thể tham khảo các loại thuốc gốc đồng hoặc sinh học (Trichoderma) để an toàn cho môi trường."

    return {"response": response}

# ── Endpoints Quản lý Lịch sử ──
@app.get("/api/history")
def get_history(user_id: str = Query(None)):
    # 1. Ưu tiên lấy từ Supabase nếu có kích hoạt
    if USE_SUPABASE and supabase:
        try:
            query = supabase.table('scan_history').select("*").order('timestamp', desc=True)
            if user_id:
                query = query.eq('user_id', user_id)
            response = query.execute()
            data_list = response.data
            history_list = []
            for item in data_list:
                history_list.append({
                    "id": item["id"],
                    "prediction": item["prediction"],
                    "probability": item["probability"],
                    "time": item["timestamp"].split(' ')[1] if ' ' in item["timestamp"] else item["timestamp"],
                    "date": item["timestamp"].split(' ')[0],
                    "image": item["image_url"]
                })
            return history_list
        except Exception as e:
            print(f"Supabase Fetch Error: {e}")
            # Nếu lỗi Supabase thì fallback xuống lấy local bên dưới

    # 2. Fallback lấy từ local files
    history_list = []
    json_files = list(HISTORY_DIR.glob("*.json"))
    json_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
    for jf in json_files:
        try:
            with open(jf, "r", encoding="utf-8") as f:
                data = json.load(f)
                history_list.append({
                    "id": data["id"],
                    "prediction": data["prediction"],
                    "probability": data["probability"],
                    "time": data["time_str"],
                    "date": data["date_str"],
                    "image": data["image_url"]
                })
        except:
            continue
    return history_list

@app.get("/api/history/{scan_id}")
def get_history_detail(scan_id: str):
    json_path = HISTORY_DIR / f"{scan_id}.json"
    if not json_path.exists():
        return JSONResponse({"success": False, "error": "Không tìm thấy bản ghi."}, status_code=404)
    
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data

@app.delete("/api/history/{scan_id}")
def delete_history_item(scan_id: str):
    json_path = HISTORY_DIR / f"{scan_id}.json"
    img_path = HISTORY_DIR / f"{scan_id}.jpg"
    
    deleted = False
    if json_path.exists():
        json_path.unlink()
        deleted = True
    if img_path.exists():
        img_path.unlink()
        deleted = True
        
    if deleted:
        return {"success": True, "message": "Đã xóa bản ghi."}
    return JSONResponse({"success": False, "error": "Không tìm thấy bản ghi để xóa."}, status_code=404)

# ── Phục vụ Giao diện và Dữ liệu ──
FRONTEND_DIR = ROOT / "frontend"

# Mount thư mục lịch sử ảnh (cả bản cũ và bản mới để đảm bảo hiển thị)
app.mount("/static/history", StaticFiles(directory=str(HISTORY_DIR)), name="static_history")
app.mount("/history", StaticFiles(directory=str(HISTORY_DIR)), name="history")

# Mount toàn bộ frontend
app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")

if __name__ == "__main__":
    print("Starting Premium Web Server at: http://localhost:8000")
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
