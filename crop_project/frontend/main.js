// --- AUDIO ENGINE (CINEMATIC SOUNDSCAPES) ---
const AudioContext = window.AudioContext || window.webkitAudioContext;
let audioCtx = null;

function initAudio() {
    if (!audioCtx) audioCtx = new AudioContext();
    if (audioCtx.state === 'suspended') audioCtx.resume();
}

function playTone(freq, type, duration) {
    if (!audioCtx) return;
    const osc = audioCtx.createOscillator();
    const gainNode = audioCtx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, audioCtx.currentTime);

    gainNode.gain.setValueAtTime(0.05, audioCtx.currentTime); // Âm lượng siêu nhỏ tinh tế
    gainNode.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);

    osc.connect(gainNode);
    gainNode.connect(audioCtx.destination);
    osc.start();
    osc.stop(audioCtx.currentTime + duration);
}

function playScanSound() {
    let i = 0;
    const interval = setInterval(() => {
        playTone(1200 + (Math.random() * 400), 'sine', 0.1);
        i++;
        if (i > 5) clearInterval(interval);
    }, 300);
}

function playSuccessSound() {
    playTone(600, 'sine', 0.1);
    setTimeout(() => playTone(1200, 'sine', 0.4), 150);
}

// --- DOM ELEMENTS ---
const btnCamera = document.getElementById('btn-camera');
const btnCapture = document.getElementById('btn-capture');
const fileUpload = document.getElementById('file-upload');
const video = document.getElementById('camera-stream');
const imgPreview = document.getElementById('preview-img');
const heatmapImg = document.getElementById('heatmap-img');
const canvas = document.getElementById('hidden-canvas');
const scannerBox = document.getElementById('scanner-box');
const radarAnim = document.getElementById('radar-animation');
const overlay = document.getElementById('loading-overlay');
const placeholder = document.getElementById('placeholder-text');

// Encyc Elements
const dynEncyc = document.getElementById('dynamic-encyc');
const placeholderEncyc = document.querySelector('.placeholder-encyc');

let stream = null;
let currentResult = null;
const HISTORY_KEY = 'crop_scan_history_v2';
let scanHistory = JSON.parse(localStorage.getItem(HISTORY_KEY) || '[]');

function init() {
    fetchHistory();
    document.getElementById('btn-clear-history').addEventListener('click', () => {
        if (confirm("Bạn có chắc muốn xóa TOÀN BỘ lịch sử trên máy chủ?")) {
            scanHistory.forEach(item => deleteHistoryItem(item.id, false));
            setTimeout(fetchHistory, 500);
        }
    });

    // Xử lý Splash Screen
    const splash = document.getElementById('splash-screen');
    const btnContinue = document.getElementById('btn-continue');

    if (btnContinue && splash) {
        btnContinue.addEventListener('click', () => {
            initAudio();
            playTone(800, 'sine', 0.2); // Âm thanh nhẹ nhàng khi bắt đầu
            splash.classList.add('fade-out');

            // Xóa khỏi DOM sau khi hiệu ứng kết thúc để tối ưu hiệu năng
            setTimeout(() => {
                splash.style.display = 'none';
            }, 800);
        });
    }

    // Xử lý Auth Modal (Đăng nhập / Đăng ký)
    const authModal = document.getElementById('auth-modal');
    const authBox = document.querySelector('.auth-box');
    const authTitle = document.querySelector('.auth-header h3');
    const btnSubmit = document.getElementById('btn-auth-submit');
    const toggleLink = document.getElementById('toggle-auth-mode');

    function toggleAuthMode(mode) {
        if (mode === 'register') {
            authBox.classList.add('register-mode');
            authTitle.innerText = "ĐĂNG KÝ TÀI KHOẢN AI CROP SCANNER";
            btnSubmit.innerText = "TẠO TÀI KHOẢN";
            toggleLink.innerHTML = "Đã có tài khoản? <span>Đăng nhập!</span>";
        } else {
            authBox.classList.remove('register-mode');
            authTitle.innerText = "ĐĂNG NHẬP HOẶC TẠO TÀI KHOẢN";
            btnSubmit.innerText = "ĐĂNG NHẬP";
            toggleLink.innerHTML = "Bạn chưa có tài khoản? <span>Đăng ký ngay!</span>";
        }
    }

    // Sử dụng Event Delegation hoặc querySelector định kỳ vì nút nằm trong dropdown
    document.addEventListener('click', (e) => {
        if (e.target.classList.contains('btn-drop-login')) {
            toggleAuthMode('login');
            authModal.style.display = 'flex';
        }
        if (e.target.classList.contains('btn-drop-register')) {
            toggleAuthMode('register');
            authModal.style.display = 'flex';
        }
    });

    if (toggleLink) {
        toggleLink.addEventListener('click', (e) => {
            e.preventDefault();
            const isRegister = authBox.classList.contains('register-mode');
            toggleAuthMode(isRegister ? 'login' : 'register');
        });
    }

    // Đóng modal khi click ra ngoài vùng trắng
    window.addEventListener('click', (e) => {
        if (e.target === authModal) {
            authModal.style.display = 'none';
        }
    });

    // Liên kết mạng xã hội (Social Login Redirect)
    const btnGoogle = document.querySelector('.btn-social.google');
    const btnFacebook = document.querySelector('.btn-social.facebook');

    if (btnGoogle) {
        btnGoogle.addEventListener('click', () => {
            window.open("https://accounts.google.com/signin", "_blank");
        });
    }

    if (btnFacebook) {
        btnFacebook.addEventListener('click', () => {
            window.open("https://www.facebook.com/login", "_blank");
        });
    }
}



btnCamera.addEventListener('click', async () => {
    initAudio();
    try {
        if (stream) {
            stopCamera();
            return;
        }
        playTone(300, 'square', 0.1);

        stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
        video.srcObject = stream;
        video.style.display = 'block';
        imgPreview.style.display = 'none';
        heatmapImg.style.display = 'none';
        radarAnim.style.display = 'block';
        placeholder.style.display = 'none';

        btnCamera.innerHTML = '<span class="icon">🛑</span> Tắt Camera';
        btnCamera.classList.replace('btn-primary', 'btn-secondary');
        btnCapture.style.display = 'inline-flex';
        scannerBox.classList.add('active');
    } catch (err) {
        alert("Lỗi Camera. Thiết bị từ chối hoặc không có webcam.");
    }
});

function stopCamera() {
    if (stream) { stream.getTracks().forEach(t => t.stop()); stream = null; }
    video.style.display = 'none';
    radarAnim.style.display = 'none';
    placeholder.style.display = 'block';
    btnCamera.innerHTML = '<span class="icon">📷</span> Bật Camera';
    btnCamera.classList.replace('btn-secondary', 'btn-primary');
    btnCapture.style.display = 'none';
    scannerBox.classList.remove('active');
}

btnCapture.addEventListener('click', () => {
    if (!stream) return;
    initAudio();
    playTone(800, 'triangle', 0.1);

    const context = canvas.getContext('2d');
    canvas.width = video.videoWidth; canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0, canvas.width, canvas.height);

    canvas.toBlob(blob => {
        const url = URL.createObjectURL(blob);
        imgPreview.src = url;
        imgPreview.style.display = 'block';
        video.style.display = 'none';
        stopCamera();
        analyzeImage(blob, url);
    }, 'image/jpeg', 0.9);
});

fileUpload.addEventListener('change', (e) => {
    initAudio();
    const file = e.target.files[0];
    if (!file) return;

    stopCamera();
    const url = URL.createObjectURL(file);
    imgPreview.src = url;
    imgPreview.style.display = 'block';
    heatmapImg.style.display = 'none';
    radarAnim.style.display = 'none';
    placeholder.style.display = 'none';

    analyzeImage(file, url);
});

// ── GỌI API & GRAD-CAM ──
async function analyzeImage(blob, imgUrl) {
    overlay.style.display = 'flex';
    scannerBox.classList.add('active');
    playScanSound(); // Kích hoạt âm thanh viễn tưởng

    const formData = new FormData();
    formData.append('file', blob, 'capture.jpg');

    try {
        const response = await fetch('/predict', { method: 'POST', body: formData });
        const data = await response.json();

        if (data.success) {
            playSuccessSound();
            if (data.details && data.details.heatmap) {
                heatmapImg.src = data.details.heatmap;
                heatmapImg.style.display = 'block';
            }
            updateEncyclopedia(data);
            fetchHistory(); // Làm mới danh sách từ server
        } else {
            alert("Lỗi AI: " + data.error);
        }
    } catch (err) {
        alert("Lỗi kết nối Máy chủ AI.");
    } finally {
        overlay.style.display = 'none';
        setTimeout(() => scannerBox.classList.remove('active'), 1000);
    }
}


// ── CẬP NHẬT UI BÁCH KHOA ──
function updateEncyclopedia(data) {
    currentResult = data; // Lưu trữ kết quả hiện tại
    placeholderEncyc.style.display = 'none';
    dynEncyc.style.display = 'block';

    const details = data.details || {};

    document.getElementById('c-name').innerText = (details.vi || data.prediction).toUpperCase();
    document.getElementById('c-sci').innerText = details.ten_khoa_hoc || "Unknown";

    const probPct = (data.probability * 100).toFixed(2);
    document.getElementById('c-prob').innerText = probPct + "%";
    document.getElementById('c-bar').style.width = probPct + "%";

    document.getElementById('c-temp').innerText = details.nhiet_do || "N/A";
    document.getElementById('c-rain').innerText = details.luong_mua || "N/A";
    document.getElementById('c-time').innerText = details.thoi_gian_sinh_truong || "N/A";

    const wList = document.getElementById('c-warnings');
    if (details.warnings) {
        wList.innerHTML = details.warnings.map(w => `<li>${w}</li>`).join('');
    } else {
        wList.innerHTML = '<li>Đang tính toán rủi ro...</li>';
    }

    document.getElementById('c-desc').innerText = details.mo_ta || "Không có báo cáo.";

    const aside = document.querySelector('.encyclopedia');
    aside.classList.remove('slide-in-right');
    void aside.offsetWidth;
    aside.classList.add('slide-in-right');
}

// ── LỊCH SỬ & DASHBOARD (SERVER-SIDE) ──
async function fetchHistory() {
    try {
        const response = await fetch('/api/history');
        scanHistory = await response.json();
        renderHistory();

        // TỰ ĐỘNG NẠP DỮ LIỆU MỚI NHẤT VÀO DASHBOARD
        if (scanHistory.length > 0) {
            loadHistoryItem(scanHistory[0].id);
        }
    } catch (err) {
        console.error("Lỗi tải lịch sử:", err);
    }
}

function renderHistory() {
    const list = document.getElementById('history-list');
    if (scanHistory.length === 0) {
        list.innerHTML = '<p class="empty-text">Bạn chưa quét loại cây nào.</p>';
        return;
    }
    list.innerHTML = scanHistory.map(item => `
        <div class="history-item" data-id="${item.id}" onclick="loadHistoryItem('${item.id}')">
            <img src="${item.image}" class="history-img" onerror="this.src='https://via.placeholder.com/50'"/>
            <div class="history-info">
                <strong>${item.prediction.toUpperCase()}</strong>
                <small>${(item.probability * 100).toFixed(1)}% • ${item.time}</small>
            </div>
            <div class="history-actions">
                <button class="btn-delete" title="Xóa" onclick="event.stopPropagation(); deleteHistoryItem('${item.id}')">
                    🗑️
                </button>
            </div>
        </div>
    `).join('');
}

async function loadHistoryItem(id) {
    try {
        // Highlight item được chọn
        document.querySelectorAll('.history-item').forEach(el => el.classList.remove('selected'));
        const activeItem = document.querySelector(`.history-item[data-id="${id}"]`);
        if (activeItem) activeItem.classList.add('selected');

        overlay.style.display = 'flex';
        const response = await fetch(`/api/history/${id}`);
        const data = await response.json();

        if (data.id) {
            // Cập nhật giao diện chính
            imgPreview.src = data.image_url;
            imgPreview.style.display = 'block';
            video.style.display = 'none';
            heatmapImg.style.display = 'none'; // Ẩn heatmap cũ nếu không lưu bản phối

            if (data.details && data.details.heatmap) {
                heatmapImg.src = data.details.heatmap;
                heatmapImg.style.display = 'block';
            }

            updateEncyclopedia(data);
            placeholder.style.display = 'none';
            playTone(400, 'sine', 0.2);
        }
    } catch (err) {
        alert("Không thể tải thông tin lịch sử.");
    } finally {
        overlay.style.display = 'none';
    }
}

async function deleteHistoryItem(id, refresh = true) {
    if (refresh && !confirm("Xóa bản ghi này?")) return;
    try {
        await fetch(`/api/history/${id}`, { method: 'DELETE' });
        if (refresh) fetchHistory();
    } catch (err) {
        console.error("Lỗi xóa:", err);
    }
}

// Modal Dashboard (Chart.js + html2pdf)
let cropChartInstance = null;
document.getElementById('btn-dashboard').addEventListener('click', () => {
    document.getElementById('modal-dashboard').style.display = 'flex';
    document.getElementById('report-date').innerText = "Ngày Khảo Sát: " + new Date().toLocaleDateString('vi-VN');

    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            p => document.getElementById('report-location').innerText = `Vị trí: B ${p.coords.latitude.toFixed(4)}, Đ ${p.coords.longitude.toFixed(4)}`,
            e => { }
        );
    }

    const stats = {};
    scanHistory.forEach(h => {
        const name = h.prediction || h.name;
        stats[name] = (stats[name] || 0) + 1;
    });

    const slist = document.getElementById('summary-list');
    if (Object.keys(stats).length === 0) {
        slist.innerHTML = "<li>Chưa có dữ liệu khảo sát.</li>";
    } else {
        slist.innerHTML = Object.keys(stats).map(k => `<li><span>${k}</span> <strong>${stats[k]} mẫu</strong></li>`).join('');
    }

    const ctx = document.getElementById('cropChart').getContext('2d');
    if (cropChartInstance) cropChartInstance.destroy();
    cropChartInstance = new Chart(ctx, {
        type: 'polarArea',
        data: {
            labels: Object.keys(stats),
            datasets: [{
                data: Object.values(stats),
                backgroundColor: ['rgba(0, 210, 255, 0.6)', 'rgba(16, 185, 129, 0.6)', 'rgba(239, 68, 68, 0.6)', 'rgba(245, 158, 11, 0.6)'],
                borderColor: '#ffffff',
                borderWidth: 1
            }]
        },
        options: { plugins: { legend: { labels: { color: '#fff' } } } }
    });
});

document.getElementById('btn-close-modal').addEventListener('click', () => {
    document.getElementById('modal-dashboard').style.display = 'none';
});

document.getElementById('btn-export-pdf').addEventListener('click', () => {
    const element = document.getElementById('pdf-report-content');

    // Tạm chỉnh UI trước khi xuất để tránh viền đen
    element.style.background = '#0a0e17';
    document.getElementById('btn-close-modal').style.display = 'none';
    document.getElementById('btn-export-pdf').style.display = 'none';

    const opt = {
        margin: 10,
        filename: 'BaoCao_NongNghiep.pdf',
        image: { type: 'jpeg', quality: 0.98 },
        html2canvas: { scale: 2 },
        jsPDF: { unit: 'mm', format: 'a4', orientation: 'portrait' }
    };

    html2pdf().set(opt).from(element).save().then(() => {
        document.getElementById('btn-close-modal').style.display = 'block';
        document.getElementById('btn-export-pdf').style.display = 'block';
        element.style.background = 'var(--bg-dark)';
    });
});

// ── PHẦN NÂNG CẤP: INTERACTIVE ENCYCLOPEDIA ──

// 1. Xử lý Chatbot AI
const chatbotBtn = document.getElementById('btn-toggle-chat');
const chatWindow = document.getElementById('chat-window');
const chatClose = document.getElementById('btn-close-chat');
const chatSend = document.getElementById('btn-send-chat');
const chatInput = document.getElementById('chat-textarea');
const chatMessages = document.getElementById('chat-messages');

chatbotBtn.addEventListener('click', () => {
    chatWindow.style.display = chatWindow.style.display === 'none' ? 'flex' : 'none';
});

chatClose.addEventListener('click', () => chatWindow.style.display = 'none');

async function sendChatMessage() {
    const text = chatInput.value.trim();
    if (!text) return;

    // Add user msg
    addMsg(text, 'user');
    chatInput.value = '';

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: text, crop: document.getElementById('c-name').innerText })
        });
        const data = await response.json();
        addMsg(data.response, 'bot');
    } catch (err) {
        addMsg("Lỗi kết nối bộ não AI.", 'bot');
    }
}

function addMsg(text, sender) {
    const div = document.createElement('div');
    div.className = `msg ${sender}`;
    div.innerText = text;
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

chatSend.addEventListener('click', sendChatMessage);
chatInput.addEventListener('keypress', (e) => { if (e.key === 'Enter') sendChatMessage(); });

// 2. Xử lý So sánh Comparison
const compareModal = document.getElementById('compare-modal');
const btnOpenCompare = document.getElementById('btn-open-compare');
const btnCloseCompare = document.getElementById('btn-close-compare');

btnOpenCompare.addEventListener('click', () => {
    const cropClass = currentResult?.prediction || 'rice';
    const scanImg = document.getElementById('preview-img').src;

    // Lấy ảnh chuẩn từ details (nếu có) hoặc tự xây dựng path chuẩn
    let healthyPath = currentResult?.details?.healthy_img;

    if (!healthyPath) {
        let cropBase = cropClass.split('_')[0];
        if (cropClass.startsWith("sweet_potato")) cropBase = "sweet_potato";
        healthyPath = `assets/healthy/${cropBase}_healthy.png`;
    }

    document.getElementById('compare-scan-img').src = scanImg;
    document.getElementById('compare-healthy-img').src = healthyPath;
    compareModal.style.display = 'flex';
});

btnCloseCompare.addEventListener('click', () => compareModal.style.display = 'none');

// 3. Xử lý Phác đồ Điều trị (Interactive Warnings)
function setupTreatmentTriggers() {
    const warnings = document.querySelectorAll('#c-warnings li');
    warnings.forEach(li => {
        li.addEventListener('click', () => showTreatmentModal(li.innerText));
    });
}

const treatModal = document.getElementById('treat-modal');
const btnCloseTreat = document.getElementById('btn-close-treat');

async function showTreatmentModal(diseaseName) {
    // Trong thực tế sẽ fetch từ API hoặc config.js (đã có TREATMENT_PROTOCOLS trong config.py)
    // Tạm thời hiển thị demo dữ liệu
    document.getElementById('treat-title').innerText = `Hướng dẫn: ${diseaseName}`;
    document.getElementById('treat-emergency').innerText = "Cách ly cây bệnh, ngưng tưới nước trực tiếp lên lá.";
    document.getElementById('treat-chemical').innerText = "Phun các loại thuốc chứa hoạt chất gốc Đồng (Copper) hoặc Mancozeb.";
    document.getElementById('treat-biological').innerText = "Sử dụng chế phẩm sinh học Trichoderma định kỳ để tăng đề kháng.";

    treatModal.style.display = 'flex';
}

btnCloseTreat.addEventListener('click', () => treatModal.style.display = 'none');

// 4. Localized Risk Alert (Dự báo rủi ro vùng)
async function triggerRiskAlert(crop) {
    const riskBox = document.getElementById('risk-alert-box');
    try {
        // Tích hợp nhẹ với Open-Meteo để lấy độ ẩm
        const res = await fetch('https://api.open-meteo.com/v1/forecast?latitude=21.0285&longitude=105.8542&hourly=relative_humidity_2m&timezone=auto');
        const data = await res.json();
        const humid = data.hourly.relative_humidity_2m[0];

        if (humid > 80) {
            riskBox.innerHTML = `⚠️ <strong>Cảnh báo rủi ro:</strong> Độ ẩm vùng bạn đang cao (${humid}%). Nguy cơ nấm mốc trên ${crop} tăng cao!`;
            riskBox.style.display = 'block';
        } else {
            riskBox.innerHTML = `✅ <strong>Trạng thái vùng:</strong> Thời tiết khô ráo, điều kiện sinh trưởng tốt cho ${crop}.`;
            riskBox.style.display = 'block';
        }
    } catch (e) {
        riskBox.style.display = 'none';
    }
}

// Cập nhật lại logic updateEncyclopedia để hỗ trợ các tính năng mới
const originalUpdateEncyclopedia = updateEncyclopedia;
updateEncyclopedia = function (data) {
    originalUpdateEncyclopedia(data);
    setupTreatmentTriggers();
    triggerRiskAlert(data.prediction);
};



init();
