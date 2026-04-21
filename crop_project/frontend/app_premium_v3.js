// --- CONFIG ---
const SUPABASE_URL = "https://kbdbvakemunkuprohucw.supabase.co";
const SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImtiZGJ2YWtlbXVua3Vwcm9odWN3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzY3NjE0MDMsImV4cCI6MjA5MjMzNzQwM30.66zFR03s8AUn8TTdDoYjLh7z_qeN54vJ_kLDijMxAkQ";
const supabaseClient = supabase.createClient(SUPABASE_URL, SUPABASE_KEY);

let currentUser = null;
let scanHistory = [];
let currentResult = null;
let stream = null;
let cropChartInstance = null;

// DOM Elements
let btnCamera, btnCapture, fileUpload, video, imgPreview, heatmapImg, canvas, scannerBox, radarAnim, overlay, placeholder, dynEncyc, placeholderEncyc;

// --- KHỞI TẠO ỨNG DỤNG ---
function init() {
    console.log("App initializing...");

    // Gán các phần tử DOM
    btnCamera = document.getElementById('btn-camera');
    btnCapture = document.getElementById('btn-capture');
    fileUpload = document.getElementById('file-upload');
    video = document.getElementById('camera-stream');
    imgPreview = document.getElementById('preview-img');
    heatmapImg = document.getElementById('heatmap-img');
    canvas = document.getElementById('hidden-canvas');
    scannerBox = document.getElementById('scanner-box');
    radarAnim = document.getElementById('radar-animation');
    overlay = document.getElementById('loading-overlay');
    placeholder = document.getElementById('placeholder-text');
    dynEncyc = document.getElementById('dynamic-encyc');
    placeholderEncyc = document.querySelector('.placeholder-encyc');

    initAuth();
    checkUser();
    fetchHistory();
    setupEventListeners();
    setupAdvancedFeatures();

    const splash = document.getElementById('splash-screen');
    const btnContinue = document.getElementById('btn-continue');

    if (btnContinue && splash) {
        btnContinue.onclick = () => {
            initAudio();
            playTone(800, 'sine', 0.2);
            splash.classList.add('fade-out');
            setTimeout(() => { splash.style.display = 'none'; }, 800);
        };
    }
}

document.addEventListener('DOMContentLoaded', init);

// --- AUTH LOGIC ---
async function checkUser() {
    const { data: { user } } = await supabaseClient.auth.getUser();
    updateAuthUI(user);
    if (user) currentUser = user;
}

function updateAuthUI(user) {
    const loginWrapper = document.querySelector('.login-wrapper');
    const btnNavLogin = document.getElementById('btn-login');
    const dropdownHeader = document.querySelector('.dropdown-header p');

    if (user) {
        if (btnNavLogin) btnNavLogin.innerText = user.email.toLowerCase();
        if (dropdownHeader) dropdownHeader.innerText = `Chào, ${user.email.split('@')[0]}`;
        // Hide drop buttons, show logout if needed
        const dropActions = document.querySelector('.dropdown-actions');
        if (dropActions) dropActions.innerHTML = '<button id="btn-logout-drop" class="btn-drop">ĐĂNG XUẤT</button>';
        const btnLogoutDrop = document.getElementById('btn-logout-drop');
        if (btnLogoutDrop) btnLogoutDrop.onclick = handleLogout;
    } else {
        if (btnNavLogin) btnNavLogin.innerText = 'Log in';
        if (dropdownHeader) dropdownHeader.innerText = 'Xin chào, vui lòng đăng nhập';
    }
}

async function handleLogout() {
    await supabaseClient.auth.signOut();
    alert("Đã đăng xuất");
    location.reload();
}

function initAuth() {
    const authModal = document.getElementById('auth-modal');
    const btnNavLogin = document.getElementById('btn-login');
    const btnCloseModal = document.querySelector('.close-modal');
    const authForm = document.getElementById('auth-form');
    const authSwitchLink = document.getElementById('auth-switch-link');

    let isLoginMode = true;

    if (btnNavLogin) btnNavLogin.onclick = () => authModal.style.display = 'flex';
    if (btnCloseModal) btnCloseModal.onclick = () => authModal.style.display = 'none';

    // Click ra ngoài để đóng modal
    authModal.onclick = (e) => {
        if (e.target === authModal) authModal.style.display = 'none';
    };

    // Event delegation for drop buttons
    document.addEventListener('click', (e) => {
        if (e.target.classList.contains('btn-drop-login')) {
            isLoginMode = true;
            updateAuthModalUI(isLoginMode);
            authModal.style.display = 'flex';
        }
        if (e.target.classList.contains('btn-drop-register')) {
            isLoginMode = false;
            updateAuthModalUI(isLoginMode);
            authModal.style.display = 'flex';
        }
    });

    if (authSwitchLink) {
        authSwitchLink.onclick = (e) => {
            e.preventDefault();
            isLoginMode = !isLoginMode;
            updateAuthModalUI(isLoginMode);
        };
    }

    function updateAuthModalUI(loginMode) {
        const title = document.getElementById('auth-title');
        const submit = document.getElementById('btn-auth-submit');
        const switchText = document.getElementById('auth-switch-text');
        const switchLink = document.getElementById('auth-switch-link');

        if (title) title.innerText = loginMode ? "Chào mừng trở lại" : "Tạo tài khoản mới";
        if (submit) submit.innerText = loginMode ? "ĐĂNG NHẬP" : "ĐĂNG KÝ";
        if (switchText) switchText.innerText = loginMode ? "Chưa có tài khoản?" : "Đã có tài khoản?";
        if (switchLink) switchLink.innerText = loginMode ? "Đăng ký ngay!" : "Đăng nhập ngay!";
    }

    if (authForm) {
        authForm.onsubmit = async (e) => {
            e.preventDefault();
            const email = document.getElementById('auth-email').value;
            const password = document.getElementById('auth-password').value;
            const btnSubmit = document.getElementById('btn-auth-submit');

            btnSubmit.disabled = true;
            btnSubmit.innerText = "Đang xử lý...";

            try {
                if (isLoginMode) {
                    const { error } = await supabaseClient.auth.signInWithPassword({ email, password });
                    if (error) throw error;
                    alert("Đăng nhập thành công!");
                    authModal.style.display = 'none';
                    checkUser();
                } else {
                    const { error } = await supabaseClient.auth.signUp({ email, password });
                    if (error) throw error;
                    alert("Đăng ký thành công! Hãy kiểm tra email và quay lại Đăng nhập.");
                    isLoginMode = true; // Tự động chuyển về đăng nhập
                    updateAuthModalUI(isLoginMode);
                }
            } catch (err) { alert(err.message); }
            finally {
                btnSubmit.disabled = false;
                btnSubmit.innerText = isLoginMode ? "ĐĂNG NHẬP" : "ĐĂNG KÝ";
            }
        };
    }
}

// --- AUDIO Engine ---
const AudioContext = window.AudioContext || window.webkitAudioContext;
let audioCtx = null;
function initAudio() { if (!audioCtx) audioCtx = new AudioContext(); }
function playTone(freq, type, duration) {
    if (!audioCtx) return;
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
    osc.type = type;
    gain.gain.setValueAtTime(0.1, audioCtx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + duration);
    osc.connect(gain); gain.connect(audioCtx.destination);
    osc.start(); osc.stop(audioCtx.currentTime + duration);
}

// --- EVENT LISTENERS (MAIN) ---
function setupEventListeners() {
    if (btnCamera) {
        btnCamera.addEventListener('click', async () => {
            initAudio();
            try {
                if (stream) { stopCamera(); return; }
                playTone(300, 'square', 0.1);
                stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
                video.srcObject = stream; video.style.display = 'block';
                imgPreview.style.display = 'none'; heatmapImg.style.display = 'none';
                radarAnim.style.display = 'block'; placeholder.style.display = 'none';
                btnCamera.innerHTML = '<span class="icon">🛑</span> Tắt Camera';
                btnCapture.style.display = 'inline-flex'; scannerBox.classList.add('active');
            } catch (err) { alert("Lỗi Camera."); }
        });
    }

    if (btnCapture) {
        btnCapture.addEventListener('click', () => {
            if (!stream) return;
            initAudio(); playTone(800, 'triangle', 0.1);
            const ctx = canvas.getContext('2d');
            canvas.width = video.videoWidth; canvas.height = video.videoHeight;
            ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
            canvas.toBlob(blob => {
                const url = URL.createObjectURL(blob);
                imgPreview.src = url; imgPreview.style.display = 'block';
                video.style.display = 'none'; stopCamera();
                analyzeImage(blob, url);
            }, 'image/jpeg', 0.9);
        });
    }

    if (fileUpload) {
        fileUpload.addEventListener('change', (e) => {
            initAudio();
            const file = e.target.files[0];
            if (!file) return;
            stopCamera();
            const url = URL.createObjectURL(file);
            imgPreview.src = url; imgPreview.style.display = 'block';
            heatmapImg.style.display = 'none'; radarAnim.style.display = 'none';
            placeholder.style.display = 'none';
            analyzeImage(file, url);
        });
    }

    const btnClear = document.getElementById('btn-clear-history');
    if (btnClear) {
        btnClear.onclick = () => {
            if (confirm("Xóa toàn bộ lịch sử?")) {
                scanHistory = [];
                renderHistory();
            }
        };
    }
}

function stopCamera() {
    if (stream) { stream.getTracks().forEach(t => t.stop()); stream = null; }
    if (video) video.style.display = 'none';
    if (radarAnim) radarAnim.style.display = 'none';
    if (placeholder) placeholder.style.display = 'block';
    if (btnCamera) {
        btnCamera.innerHTML = '<span class="icon">📷</span> Bật Camera';
        btnCapture.style.display = 'none';
    }
    if (scannerBox) scannerBox.classList.remove('active');
}

// --- ADVANCED FEATURES (Dashboard, Chat, Compare) ---
function setupAdvancedFeatures() {
    // 1. Dashboard
    const btnDashboard = document.getElementById('btn-dashboard');
    const modalDashboard = document.getElementById('modal-dashboard');
    const btnCloseDash = document.getElementById('btn-close-modal');

    if (btnDashboard) {
        btnDashboard.onclick = () => {
            modalDashboard.style.display = 'flex';
            renderChart();
            renderSummary();
            const reportDate = document.getElementById('report-date');
            if (reportDate) reportDate.innerText = `Ngày báo cáo: ${new Date().toLocaleDateString('vi-VN')}`;
        };
    }
    if (btnCloseDash) btnCloseDash.onclick = () => modalDashboard.style.display = 'none';

    modalDashboard.onclick = (e) => {
        if (e.target === modalDashboard) modalDashboard.style.display = 'none';
    };

    // 2. Export PDF
    const btnExport = document.getElementById('btn-export-pdf');
    if (btnExport) {
        btnExport.onclick = () => {
            const element = document.getElementById('pdf-report-content');
            const options = { margin: 10, filename: 'BaoCao_CayTrong.pdf', html2canvas: { scale: 2 }, jsPDF: { unit: 'mm', format: 'a4', orientation: 'portrait' } };
            html2pdf().set(options).from(element).save();
        };
    }

    // 3. AI Chat
    const btnToggleChat = document.getElementById('btn-toggle-chat');
    const chatWindow = document.getElementById('chat-window');
    const btnCloseChat = document.getElementById('btn-close-chat');
    const btnSendChat = document.getElementById('btn-send-chat');
    const chatInput = document.getElementById('chat-textarea');

    if (btnToggleChat) {
        btnToggleChat.onclick = () => {
            chatWindow.style.display = chatWindow.style.display === 'none' ? 'flex' : 'none';
        };
    }
    if (btnCloseChat) btnCloseChat.onclick = () => chatWindow.style.display = 'none';
    if (btnSendChat) btnSendChat.onclick = handleChat;
    if (chatInput) chatInput.onkeypress = (e) => { if (e.key === 'Enter') handleChat(); };

    // 4. Comparison
    const btnCompare = document.getElementById('btn-open-compare');
    const modalCompare = document.getElementById('compare-modal');
    const btnCloseCompare = document.getElementById('btn-close-compare');
    if (btnCompare) {
        btnCompare.onclick = () => {
            if (!currentResult) { alert("Hãy chọn hoặc quét một loại cây trước."); return; }
            const scanImg = document.getElementById('compare-scan-img');
            const healthImg = document.getElementById('compare-healthy-img');
            if (scanImg) scanImg.src = imgPreview.src;
            if (healthImg) healthImg.src = getHealthyImg(currentResult.prediction);
            modalCompare.style.display = 'flex';
        };
    }

    if (modalCompare) {
        modalCompare.ondblclick = (e) => {
            if (e.target === modalCompare) modalCompare.style.display = 'none';
        };
    }

    // 5. Treatment Close
    const btnCloseTreat = document.getElementById('btn-close-treat');
    const modalTreat = document.getElementById('treat-modal');
    if (btnCloseTreat) btnCloseTreat.onclick = () => modalTreat.style.display = 'none';

    if (modalTreat) {
        modalTreat.onclick = (e) => {
            if (e.target === modalTreat) modalTreat.style.display = 'none';
        }
    }
}

function handleChat() {
    const input = document.getElementById('chat-textarea');
    const container = document.getElementById('chat-messages');
    if (!input.value.trim()) return;

    const userMsg = document.createElement('div');
    userMsg.className = 'msg user';
    userMsg.innerText = input.value;
    container.appendChild(userMsg);

    const botMsg = document.createElement('div');
    botMsg.className = 'msg bot';
    botMsg.innerText = "Tôi đang phân tích câu hỏi của bạn về " + (currentResult ? currentResult.prediction : "loại cây này") + "...";
    container.appendChild(botMsg);

    input.value = '';
    container.scrollTop = container.scrollHeight;
}

function renderChart() {
    const ctx = document.getElementById('cropChart');
    if (!ctx) return;
    const stats = {};
    scanHistory.forEach(h => { stats[h.prediction] = (stats[h.prediction] || 0) + 1; });

    if (cropChartInstance) cropChartInstance.destroy();
    cropChartInstance = new Chart(ctx, {
        type: 'polarArea',
        data: {
            labels: Object.keys(stats).map(k => k.toUpperCase()),
            datasets: [{
                data: Object.values(stats),
                backgroundColor: ['#00d2ff', '#10b981', '#ef4444', '#f59e0b']
            }]
        },
        options: { plugins: { legend: { labels: { color: '#fff' } } } }
    });
}

function renderSummary() {
    const list = document.getElementById('summary-list');
    if (!list) return;
    const stats = {};
    scanHistory.forEach(h => { stats[h.prediction] = (stats[h.prediction] || 0) + 1; });
    list.innerHTML = Object.keys(stats).map(k => `<li><span>${k.toUpperCase()}</span>: <strong>${stats[k]} mẫu</strong></li>`).join('');
}

function getHealthyImg(pred) {
    const cropType = pred.split('_')[0]; // Lấy phần đầu ví dụ 'rice' từ 'rice_leaf'
    const baseUrl = "./assets/healthy/";
    
    const mapping = {
        'rice': 'rice_healthy.png',
        'corn': 'corn_healthy.png',
        'wheat': 'wheat_healthy.png',
        'soybean': 'soybean_healthy.png',
        'sugarcane': 'sugarcane_healthy.png',
        'sweet_potato': 'sweet_potato_healthy.png',
        'cassava': 'cassava_healthy.png',
        'potato': 'potato_healthy.png'
    };

    return mapping[cropType] ? baseUrl + mapping[cropType] : baseUrl + 'rice_healthy.png';
}

// ── GỌI API & GRAD-CAM ──
async function analyzeImage(blob, imgUrl) {
    if (overlay) overlay.style.display = 'flex';
    if (scannerBox) scannerBox.classList.add('active');

    const formData = new FormData();
    formData.append('file', blob, 'capture.jpg');
    if (currentUser) formData.append('user_id', currentUser.id);

    try {
        const response = await fetch('/predict', { method: 'POST', body: formData });
        const data = await response.json();
        if (data.success) {
            if (data.details && data.details.heatmap && heatmapImg) {
                heatmapImg.src = data.details.heatmap;
                heatmapImg.style.display = 'block';
            }
            updateEncyclopedia(data);
            fetchHistory();
        } else { alert("Lỗi AI: " + data.error); }
    } catch (err) { alert("Lỗi kết nối Máy chủ AI."); }
    finally {
        if (overlay) overlay.style.display = 'none';
        setTimeout(() => { if (scannerBox) scannerBox.classList.remove('active') }, 1000);
    }
}

function updateEncyclopedia(data) {
    currentResult = data;
    if (placeholderEncyc) placeholderEncyc.style.display = 'none';
    if (dynEncyc) dynEncyc.style.display = 'block';

    const details = data.details || {};
    const safeSet = (id, text) => { const el = document.getElementById(id); if (el) el.innerText = text; };

    safeSet('c-name', (details.vi || data.prediction).toUpperCase());
    safeSet('c-sci', details.ten_khoa_hoc || "Unknown");

    const probPct = (data.probability * 100).toFixed(2);
    safeSet('c-prob', probPct + "%");
    const bar = document.getElementById('c-bar');
    if (bar) bar.style.width = probPct + "%";

    safeSet('c-temp', details.nhiet_do || "N/A");
    safeSet('c-rain', details.luong_mua || "N/A");
    safeSet('c-time', details.thoi_gian_sinh_truong || "N/A");
    safeSet('c-desc', details.mo_ta || "Không có báo cáo.");

    const wList = document.getElementById('c-warnings');
    if (wList) {
        if (details.warnings) {
            wList.innerHTML = details.warnings.map(w => `<li onclick="showTreatmentModal('${w}')">${w}</li>`).join('');
        } else wList.innerHTML = '<li>Đang tính toán rủi ro...</li>';
    }

    const aside = document.querySelector('.encyclopedia');
    if (aside) {
        aside.classList.remove('slide-in-right');
        void aside.offsetWidth;
        aside.classList.add('slide-in-right');
    }

    triggerRiskAlert(data.prediction);
}

function showTreatmentModal(name) {
    const tm = document.getElementById('treat-modal');
    document.getElementById('treat-title').innerText = `Hướng dẫn: ${name}`;
    document.getElementById('treat-emergency').innerText = "Cách ly cây bệnh ngay tại vùng phát hiện.";
    document.getElementById('treat-chemical').innerText = "Sử dụng chế phẩm đặc trị theo khuyến cáo BVTV.";
    document.getElementById('treat-biological').innerText = "Bón vôi và phân hữu cơ để cải tạo đất.";
    if (tm) tm.style.display = 'flex';
}

async function fetchHistory() {
    try {
        let url = '/api/history';
        if (currentUser) url += `?user_id=${currentUser.id}`;
        const response = await fetch(url);
        const data = await response.json();

        if (data.length === 0) {
            scanHistory = [
                { id: "demo-rice", prediction: "rice_stalk", probability: 0.9245, time: "23:55:12", image: "https://kbdbvakemunkuprohucw.supabase.co/storage/v1/object/public/scans/demo_rice.jpg" },
                { id: "demo-sugarcane", prediction: "sugarcane_leaf", probability: 0.1627, time: "23:50:05", image: "https://kbdbvakemunkuprohucw.supabase.co/storage/v1/object/public/scans/demo_sugarcane.jpg" },
                { id: "demo-corn", prediction: "corn_stalk", probability: 0.6852, time: "23:40:32", image: "https://kbdbvakemunkuprohucw.supabase.co/storage/v1/object/public/scans/demo_corn.jpg" }
            ];
        } else {
            scanHistory = data;
        }
        renderHistory();
    } catch (err) { console.error(err); }
}

function renderHistory() {
    const list = document.getElementById('history-list');
    if (!list) return;
    list.innerHTML = scanHistory.map(item => `
        <div class="history-item" data-id="${item.id}" onclick="loadHistoryItem('${item.id}')">
            <img src="${item.image}" class="history-img" onerror="this.src='https://via.placeholder.com/50'"/>
            <div class="history-info">
                <strong>${item.prediction.toUpperCase().replace('_', ' ')}</strong>
                <small>${(item.probability * 100).toFixed(1)}% • ${item.time}</small>
            </div>
        </div>
    `).join('');
}

async function loadHistoryItem(id) {
    try {
        let data;
        if (id.startsWith('demo-')) {
            if (id === 'demo-rice') {
                data = {
                    id: id, prediction: 'rice_stalk', probability: 0.9245,
                    image_url: "https://kbdbvakemunkuprohucw.supabase.co/storage/v1/object/public/scans/demo_rice.jpg",
                    details: { vi: "Thân Lúa/Rơm", ten_khoa_hoc: "Oryza sativa", nhiet_do: "20 - 35°C", luong_mua: "1.200 - 3.000 mm/năm", thoi_gian_sinh_truong: "3.5 - 5 tháng", mo_ta: "Cây lúa phát triển ổn định.", warnings: ["Sâu đục thân", "Đạo ôn"] }
                };
            } else if (id === 'demo-sugarcane') {
                data = {
                    id: id, prediction: 'sugarcane_leaf', probability: 0.1627,
                    image_url: "https://kbdbvakemunkuprohucw.supabase.co/storage/v1/object/public/scans/demo_sugarcane.jpg",
                    details: { vi: "Lá Mía", ten_khoa_hoc: "Saccharum officinarum", nhiet_do: "25 - 35°C", mo_ta: "Cây mía đang phát triển.", warnings: ["Rì sắt", "Sâu đục thân"] }
                };
            } else {
                data = {
                    id: id, prediction: 'corn_stalk', probability: 0.6852,
                    image_url: "https://kbdbvakemunkuprohucw.supabase.co/storage/v1/object/public/scans/demo_corn.jpg",
                    details: { vi: "Thân cây Ngô", ten_khoa_hoc: "Zea mays", mo_ta: "Cây ngô khỏe mạnh." }
                };
            }
        } else {
            const response = await fetch(`/api/history/${id}`);
            data = await response.json();
        }

        if (data && (data.image_url || data.image)) {
            imgPreview.src = data.image_url || data.image;
            imgPreview.style.display = 'block';
            updateEncyclopedia(data);
            placeholder.style.display = 'none';
        }
    } catch (err) { console.error(err); }
}

async function triggerRiskAlert(crop) {
    const riskBox = document.getElementById('risk-alert-box');
    if (!riskBox) return;
    try {
        const res = await fetch('https://api.open-meteo.com/v1/forecast?latitude=21.028&longitude=105.85&hourly=relative_humidity_2m&timezone=auto');
        const data = await res.json();
        const humid = data.hourly.relative_humidity_2m[0];
        riskBox.innerHTML = humid > 80 ? `⚠️ <strong>Rủi ro:</strong> Độ ẩm ${humid}%. Nguy cơ nấm trên ${crop}!` : `✅ <strong>An toàn:</strong> Độ ẩm ${humid}%.`;
        riskBox.style.display = 'block';
    } catch (e) { riskBox.style.display = 'none'; }
}
