"""
config.py
=========
Cấu hình trung tâm cho toàn bộ dự án.
Thay đổi tham số tại đây sẽ ảnh hưởng tất cả các file khác.
"""

from pathlib import Path

# ── Đường dẫn ──────────────────────────────────────────────
BASE_DIR      = Path(__file__).parent.parent # Trỏ ra thư mục gốc của dự án
DATA_DIR      = BASE_DIR / "data"
RAW_DIR       = DATA_DIR / "raw"
SYNTHETIC_DIR = DATA_DIR / "synthetic"
TRAIN_DIR     = DATA_DIR / "train"
VAL_DIR       = DATA_DIR / "val"
TEST_DIR      = DATA_DIR / "test"
MODEL_DIR     = BASE_DIR / "models"
STATIC_DIR    = BASE_DIR / "static"
LOG_DIR       = BASE_DIR / "logs"
HISTORY_DIR   = BASE_DIR / "frontend" / "history"

# ── Cấu hình Supabase ──────────────────────────────────────
SUPABASE_URL = "https://kbdbvakemunkuprohucw.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImtiZGJ2YWtlbXVua3Vwcm9odWN3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzY3NjE0MDMsImV4cCI6MjA5MjMzNzQwM30.66zFR03s8AUn8TTdDoYjLh7z_qeN54vJ_kLDijMxAkQ" 
USE_SUPABASE = True
# ──────────────────────────────────────────────────────────

# Tạo thư mục nếu chưa có
for d in [MODEL_DIR, LOG_DIR, SYNTHETIC_DIR, HISTORY_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Các loại cây lương thực ────────────────────────────────
CLASSES = [
    "rice_leaf", "rice_stalk", "rice_product",
    "corn_leaf", "corn_stalk", "corn_product",
    "wheat_leaf", "wheat_stalk", "wheat_product",
    "soybean_leaf", "soybean_stalk", "soybean_product",
    "sugarcane_leaf", "sugarcane_stalk", "sugarcane_product",
    "sweet_potato_leaf", "sweet_potato_stalk", "sweet_potato_product",
    "cassava_leaf", "cassava_stalk", "cassava_product",
    "potato_leaf", "potato_stalk", "potato_product",
]

CLASS_INFO = {
    "rice_leaf":      {"vi": "Lá Lúa",       "en": "Rice Leaf",      "emoji": "🌿"},
    "rice_stalk":     {"vi": "Thân Lúa/Rơm", "en": "Rice Stalk",     "emoji": "🌾"},
    "rice_product":   {"vi": "Hạt/Bông Lúa", "en": "Rice Product",   "emoji": "🍚"},
    
    "corn_leaf":      {"vi": "Lá Ngô",       "en": "Corn Leaf",      "emoji": "🌿"},
    "corn_stalk":     {"vi": "Thân Ngô",     "en": "Corn Stalk",     "emoji": "🎋"},
    "corn_product":   {"vi": "Bắp Ngô",      "en": "Corn Product",   "emoji": "🌽"},
    
    "wheat_leaf":     {"vi": "Lá Lúa mì",    "en": "Wheat Leaf",     "emoji": "🌿"},
    "wheat_stalk":    {"vi": "Thân Lúa mì",  "en": "Wheat Stalk",    "emoji": "🌾"},
    "wheat_product":  {"vi": "Bông Lúa mì",  "en": "Wheat Product",  "emoji": "🍞"},
    
    "soybean_leaf":   {"vi": "Lá Đậu nành",  "en": "Soybean Leaf",   "emoji": "🌿"},
    "soybean_stalk":  {"vi": "Thân Đậu nành","en": "Soybean Stalk",  "emoji": "🌿"},
    "soybean_product":{"vi": "Hạt Đậu nành", "en": "Soybean Product","emoji": "🌱"},
    
    "sugarcane_leaf": {"vi": "Lá Mía",       "en": "Sugarcane Leaf", "emoji": "🌿"},
    "sugarcane_stalk":{"vi": "Thân Mía",     "en": "Sugarcane Stalk","emoji": "🎋"},
    "sugarcane_product":{"vi": "Khúc Mía",   "en": "Sugarcane Product","emoji": "🎋"},
    
    "sweet_potato_leaf": {"vi": "Lá Khoai lang", "en": "Sweet Potato Leaf", "emoji": "🌿"},
    "sweet_potato_stalk":{"vi": "Dây Khoai lang","en": "Sweet Potato Stalk","emoji": "🌿"},
    "sweet_potato_product":{"vi": "Củ Khoai lang","en": "Sweet Potato Tuber","emoji": "🍠"},
    
    "cassava_leaf":   {"vi": "Lá Sắn",       "en": "Cassava Leaf",   "emoji": "🌿"},
    "cassava_stalk":  {"vi": "Thân Sắn",     "en": "Cassava Stalk",  "emoji": "🎋"},
    "cassava_product":{"vi": "Củ Sắn",       "en": "Cassava Tuber",  "emoji": "🥔"},
    
    "potato_leaf":    {"vi": "Lá Khoai tây", "en": "Potato Leaf",    "emoji": "🌿"},
    "potato_stalk":   {"vi": "Thân Khoai tây","en": "Potato Stalk",  "emoji": "🌿"},
    "potato_product": {"vi": "Củ Khoai tây", "en": "Potato Tuber",   "emoji": "🥔"},
}

# ── Thông tin chi tiết từng loại cây ──────────────────────
CROP_DETAILS = {
    "rice": {
        "vi": "Lúa",
        "ten_khoa_hoc": "Oryza sativa",
        "ho": "Poaceae (Hòa thảo)",
        "mua_vu": "Vụ Đông Xuân (tháng 11-3), Vụ Hè Thu (tháng 5-9)",
        "thoi_gian_sinh_truong": "90 - 150 ngày",
        "nhiet_do": "20 - 35°C",
        "luong_mua": "1.000 - 2.000 mm/năm",
        "dat": "Đất phù sa, đất ngập nước",
        "san_pham": "Gạo, cám gạo, rơm rạ, bột gạo, rượu gạo",
        "dinh_duong": "Tinh bột (80%), Protein (7%), Vitamin B1, B3, Sắt",
        "vung_trong": "Đồng bằng sông Cửu Long, Đồng bằng sông Hồng",
        "san_luong_vn": "~43 triệu tấn/năm (top 5 thế giới)",
        "mo_ta": "Lúa là cây lương thực chủ lực của Việt Nam và châu Á, nuôi sống hơn 3.5 tỷ người trên thế giới. Việt Nam là một trong những nước xuất khẩu gạo lớn nhất thế giới.",
        "warnings": ["Bệnh Đạo Ôn", "Bệnh Rầy Nâu", "Rủi ro Ngập Mặn"],
        "healthy_img": "assets/healthy/rice_healthy.png"
    },
    "corn": {
        "vi": "Ngô",
        "ten_khoa_hoc": "Zea mays",
        "ho": "Poaceae (Hòa thảo)",
        "mua_vu": "Vụ Xuân (tháng 2-6), Vụ Thu Đông (tháng 8-12)",
        "thoi_gian_sinh_truong": "90 - 120 ngày",
        "nhiet_do": "18 - 32°C",
        "luong_mua": "600 - 1.200 mm/năm",
        "dat": "Đất phù sa, đất đỏ bazan, đất thịt nhẹ",
        "san_pham": "Ngô hạt, bắp luộc, bột ngô, thức ăn chăn nuôi, ethanol",
        "dinh_duong": "Tinh bột (72%), Protein (9%), Chất xơ, Vitamin A, B, Kẽm",
        "vung_trong": "Tây Nguyên, Đông Bắc, Tây Bắc, Bắc Trung Bộ",
        "san_luong_vn": "~4.5 triệu tấn/năm",
        "mo_ta": "Ngô là cây lương thực quan trọng thứ 2 sau lúa, được trồng rộng rãi ở vùng cao và trung du. Ngô vừa là thực phẩm cho người, vừa là nguyên liệu chính cho ngành chăn nuôi.",
        "warnings": ["Sâu Keo Mùa Thu", "Bệnh Rỉ sắt Ngô", "Giữ ẩm Giai đoạn Trổ cờ"],
        "healthy_img": "assets/healthy/corn_healthy.png"
    },
    "wheat": {
        "vi": "Lúa mì",
        "ten_khoa_hoc": "Triticum aestivum",
        "ho": "Poaceae (Hòa thảo)",
        "mua_vu": "Mùa Đông (tháng 10-4 ở vùng ôn đới)",
        "thoi_gian_sinh_truong": "120 - 180 ngày",
        "nhiet_do": "12 - 25°C",
        "luong_mua": "300 - 900 mm/năm",
        "dat": "Đất thịt, đất phù sa, thoát nước tốt",
        "san_pham": "Bột mì, bánh mì, mì sợi, bánh ngọt, bia",
        "dinh_duong": "Tinh bột (71%), Protein (13%), Gluten, Vitamin B, Sắt, Kẽm",
        "vung_trong": "Không trồng phổ biến ở VN; trồng nhiều ở Trung Quốc, Ấn Độ, Mỹ, Nga",
        "san_luong_vn": "Nhập khẩu ~6 triệu tấn/năm",
        "mo_ta": "Lúa mì là cây lương thực quan trọng nhất thế giới về diện tích gieo trồng. Bột mì là nguyên liệu chính để làm bánh mì, mì sợi và hàng trăm loại thực phẩm chế biến khác.",
        "warnings": ["Bệnh rỉ sắt (xuất hiện đốm đỏ ở mặt sau lá).", "Bệnh đạo ôn lúa mì và phấn trắng.","Cần nhiệt độ lạnh và khô héo mùa trổ bông."],
        "healthy_img": "assets/healthy/wheat_healthy.png"
    },
    "soybean": {
        "vi": "Đậu nành",
        "ten_khoa_hoc": "Glycine max",
        "ho": "Fabaceae (Đậu)",
        "mua_vu": "Vụ Xuân (tháng 2-5), Vụ Đông (tháng 9-12)",
        "thoi_gian_sinh_truong": "80 - 120 ngày",
        "nhiet_do": "20 - 30°C",
        "luong_mua": "500 - 800 mm/năm",
        "dat": "Đất thịt nhẹ, đất phù sa, pH 6.0-7.0",
        "san_pham": "Đậu phụ, sữa đậu nành, tương, dầu đậu nành, nước tương, tempeh",
        "dinh_duong": "Protein (36%), Chất béo (20%), Isoflavone, Canxi, Sắt, Vitamin K",
        "vung_trong": "Đồng bằng sông Hồng, Tây Nguyên, Đông Nam Bộ",
        "san_luong_vn": "~150 nghìn tấn/năm",
        "mo_ta": "Đậu nành là nguồn protein thực vật giàu nhất, được mệnh danh là 'thịt của nông dân'. Sản phẩm chế biến từ đậu nành rất đa dạng và là thành phần không thể thiếu trong ẩm thực châu Á.",
        "warnings": ["Bệnh gỉ sắt, rệp sáp hại cuống rễ.", "Dòi đục nõn cắn phá mầm mọc sớm."],
        "healthy_img": "assets/healthy/soybean_healthy.png"
    },
    "sugarcane": {
        "vi": "Mía",
        "ten_khoa_hoc": "Saccharum officinarum",
        "ho": "Poaceae (Hòa thảo)",
        "mua_vu": "Trồng tháng 1-3, thu hoạch sau 10-14 tháng",
        "thoi_gian_sinh_truong": "10 - 14 tháng",
        "nhiet_do": "25 - 35°C",
        "luong_mua": "1.500 - 2.500 mm/năm",
        "dat": "Đất phù sa, đất đỏ bazan, giàu hữu cơ",
        "san_pham": "Đường cát, mật mía, rượu rum, ethanol, giấy, phân compost",
        "dinh_duong": "Đường sucrose (12-17%), Chất xơ, Canxi, Sắt, Kali",
        "vung_trong": "Khánh Hòa, Phú Yên, Gia Lai, Tây Ninh, Thanh Hóa",
        "san_luong_vn": "~12 triệu tấn mía/năm",
        "mo_ta": "Mía là nguyên liệu chính để sản xuất đường. Ngoài ra, bã mía còn được dùng làm nhiên liệu sinh học, giấy và phân bón hữu cơ. Mía là cây công nghiệp quan trọng ở nhiều tỉnh miền Trung.",
        "warnings": ["Sâu đục thân mía (khoét rỗng lõi làm gãy đổ).", "Bệnh đốm đỏ, chồi cỏ.", "Rệp xơ trắng, bọ hung hại rễ rễ đen."],
        "healthy_img": "assets/healthy/sugarcane_healthy.png"
    },
    "sweet_potato": {
        "vi": "Khoai lang",
        "ten_khoa_hoc": "Ipomoea batatas",
        "ho": "Convolvulaceae (Bìm bìm)",
        "mua_vu": "Vụ Đông (tháng 9-12), Vụ Xuân (tháng 1-4)",
        "thoi_gian_sinh_truong": "90 - 150 ngày",
        "nhiet_do": "20 - 30°C",
        "luong_mua": "750 - 1.500 mm/năm",
        "dat": "Đất cát pha, đất nhẹ, thoát nước tốt",
        "san_pham": "Khoai luộc, khoai nướng, bột khoai, miến, tinh bột, rượu",
        "dinh_duong": "Tinh bột (20%), Beta-carotene (khoai cam), Vitamin A, C, B6, Kali, Chất xơ",
        "vung_trong": "Vĩnh Long, Đắk Lắk, Gia Lai, Thanh Hóa, Nghệ An",
        "san_luong_vn": "~1.3 triệu tấn/năm",
        "mo_ta": "Khoai lang là cây lương thực phụ quan trọng, dễ trồng và chịu hạn tốt. Khoai lang giàu vitamin A (đặc biệt loại ruột cam), chất xơ và chất chống oxy hóa, là thực phẩm tốt cho sức khỏe.",
        "warnings": ["Bọ hà hại khoai lang (Sùng khoai cắn nát ruột).", "Bệnh thối củ do nấm mốc hoặc úng nước.", "Bệnh héo rũ, sương mai trên lá non."],
        "healthy_img": "assets/healthy/sweet_potato_healthy.png"
    },
    "cassava": {
        "vi": "Sắn",
        "ten_khoa_hoc": "Manihot esculenta",
        "ho": "Euphorbiaceae (Thầu dầu)",
        "mua_vu": "Trồng tháng 4-5, thu hoạch sau 8-12 tháng",
        "thoi_gian_sinh_truong": "8 - 12 tháng",
        "nhiet_do": "25 - 35°C",
        "luong_mua": "1.000 - 1.500 mm/năm",
        "dat": "Đất đồi dốc, phèn, chua nhẹ",
        "san_pham": "Tinh bột sắn, bột năng, rượu cồn, cồn, mì chính.",
        "dinh_duong": "Tinh bột (28-35%), Vitamin C, Niacin, Riboflavin.",
        "vung_trong": "Tây Nguyên, Đông Nam Bộ, Miền núi Bắc Bộ",
        "san_luong_vn": "~10.5 triệu tấn",
        "mo_ta": "Sắn (khoai mì) là cây công nghiệp quan trọng chủ lực để sản xuất tinh bột xuất khẩu. Việt Nam xuất khẩu sắn đứng top thế giới. Dễ trồng, chịu khô hạn cực tốt.",
        "warnings": ["Bệnh Khảm lá Sắn (Virus khảm lá) làm teo tóp diện tích lá.", "Bệnh chổi rồng.", "Nhện đỏ, bọ phấn trắng hút nhựa lá."],
        "healthy_img": "assets/healthy/cassava_healthy.png"
    },
    "potato": {
        "vi": "Khoai tây",
        "ten_khoa_hoc": "Solanum tuberosum",
        "ho": "Solanaceae (Cà)",
        "mua_vu": "Vụ Đông Xuân (tháng 10-2)",
        "thoi_gian_sinh_truong": "80 - 120 ngày",
        "nhiet_do": "15 - 22°C",
        "luong_mua": "500 - 800 mm/năm",
        "dat": "Đất thịt nhẹ, đất cát pha, thoát nước tốt, pH 5.5-6.5",
        "san_pham": "Khoai tây chiên, khoai tây nghiền, chips, tinh bột, rượu vodka",
        "dinh_duong": "Tinh bột (17%), Vitamin C, B6, Kali, Chất xơ, Mangan",
        "vung_trong": "Đà Lạt (Lâm Đồng), Bắc Giang, Thái Bình, Hải Dương",
        "san_luong_vn": "~350 nghìn tấn/năm",
        "mo_ta": "Khoai tây là cây lương thực phổ biến thứ 4 thế giới. Ở Việt Nam, khoai tây Đà Lạt nổi tiếng với chất lượng cao. Khoai tây giàu vitamin C, kali và là nguyên liệu cho nhiều món ăn quen thuộc.",
        "warnings": ["Bệnh mốc sương lây lan nhanh trong mùa lạnh sương mù.", "Bệnh thối củ vi khuẩn.", "Sâu xám cắt gốc, rệp sáp hại lá."],
        "healthy_img": "assets/healthy/potato_healthy.png"
    },
}

NUM_CLASSES = len(CLASSES)

# ── Tham số ảnh ────────────────────────────────────────────
IMG_SIZE        = (224, 224)   # Giá trị mặc định
IMG_CHANNELS    = 3
INPUT_SHAPE     = (*IMG_SIZE, IMG_CHANNELS)

# ── Tham số huấn luyện ─────────────────────────────────────
BATCH_SIZE      = 32           # Khôi phục cho MobileNetV2
EPOCHS_FROZEN   = 10           # Rút ngắn vì bài toán còn 8 lớp
EPOCHS_FINETUNE = 15           # Rút ngắn để train nhanh
LEARNING_RATE   = 1e-3
FINETUNE_LR     = 1e-5
DROPOUT_RATE    = 0.4
UNFREEZE_LAYERS = 50           # Mở băng 50 lớp cuối


# ── Tham số dataset ────────────────────────────────────────
TRAIN_RATIO     = 0.70
VAL_RATIO       = 0.15
TEST_RATIO      = 0.15
RANDOM_SEED     = 42
MIN_IMAGES      = 50           # Tối thiểu ảnh mỗi class

# -- Advanced Preprocessing ----------------------------------
USE_CLAHE       = True         # Cân bằng tương phản cho ảnh bị lóa màn hình
USE_DENOISE     = True         # Khử nhiễu Moiré (vân sọc)
PREPROCESS_MODE = "advanced"   # Chế độ xử lý ảnh nâng cao

# -- Early stopping -----------------------------------------
PATIENCE        = 7
MIN_DELTA       = 1e-4

# ── Model ──────────────────────────────────────────────────
MODEL_NAME      = "crop_classifier"
BEST_MODEL_PATH = MODEL_DIR / f"{MODEL_NAME}_best.h5"
LAST_MODEL_PATH = MODEL_DIR / f"{MODEL_NAME}_last.h5"
HISTORY_PATH    = MODEL_DIR / "training_history.json"

# ── Streamlit app ──────────────────────────────────────────
APP_TITLE       = "Nhận Diện Cây Lương Thực"
APP_ICON        = "🌾"
MAX_UPLOAD_MB   = 10

# ── Dữ liệu Điều trị Chuyên gia ──────────────────────────────
TREATMENT_PROTOCOLS = {
    "Bệnh Đạo Ôn": {
        "title": "Phác đồ Điều trị Bệnh Đạo Ôn",
        "emergency": "Ngưng bón phân đạm ngay lập tức.",
        "chemical": "Phun các loại thuốc chứa hoạt chất Tricyclazole hoặc Fenoxanil.",
        "biological": "Sử dụng chế phẩm Trichoderma để đối kháng nấm."
    },
    "Bệnh Rầy Nâu": {
        "title": "Xử lý Rầy Nâu hại lúa",
        "emergency": "Tháo nước vào ruộng để rầy leo lên cao.",
        "chemical": "Sử dụng thuốc chứa hoạt chất Pymetrozine hoặc Dinotefuran.",
        "biological": "Bảo vệ các loài thiên địch như nhện, bọ xít mù xanh."
    },
    "Sâu Keo Mùa Thu": {
        "title": "Diệt Sâu Keo Mùa Thu trên Ngô",
        "emergency": "Ngắt bỏ ổ trứng và sâu non tập trung.",
        "chemical": "Spinetoram (Radient) hoặc Emamectin benzoate.",
        "biological": "Sử dụng nấm ký sinh Beauveria hoặc vi khuẩn Bacillus thuringiensis (Bt)."
    },
    "Bệnh Rỉ sắt Ngô": {
        "title": "Trị Bệnh Rỉ sắt trên Ngô",
        "emergency": "Tỉa bỏ lá bệnh nặng để thông thoáng.",
        "chemical": "Phun thuốc có gốc đồng hoặc hoạt chất Azoxystrobin + Difenoconazole.",
        "biological": "Tăng cường bón phân Kali để tăng sức đề kháng."
    },
    # Thêm các loại khác tương tự...
}
