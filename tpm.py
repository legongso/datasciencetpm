import sys
import os
import subprocess

# 필요한 패키지 자동 설치
required_packages = ['streamlit', 'numpy', 'pandas', 'joblib', 'scikit-learn']
for package in required_packages:
    try:
        __import__(package if package != 'scikit-learn' else 'sklearn')
    except ImportError:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])

# streamlit run으로 자동 재실행
if os.environ.get('STREAMLIT_RUNNING') != '1':
    os.environ['STREAMLIT_RUNNING'] = '1'
    from streamlit.web import cli as stcli
    sys.argv = ["streamlit", "run", os.path.abspath(__file__)]
    sys.exit(stcli.main())

# ===== Streamlit 앱 코드 =====
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import joblib

st.set_page_config(
    page_title="방울토마토 착과율 예측",
    page_icon="🍅",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===== CSS =====
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"], button, input, optgroup, select, textarea,
.stApp, .stApp * {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Helvetica Neue', sans-serif !important;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
}

/* === 다크 베이스 === */
.stApp,
[data-testid="stAppViewContainer"] {
    background: #0a0b0d !important;
}
[data-testid="stHeader"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
.main,
.block-container {
    background: transparent !important;
}

.main .block-container {
    position: relative;
    z-index: 2;
    padding-top: 3rem;
    max-width: 1200px;
}

/* === GLASS BASE === */
.glass,
[data-testid="stColumn"]:has(.col-glass-marker) {
    position: relative;
    background: rgba(255, 255, 255, 0.04);
    backdrop-filter: blur(24px) saturate(140%);
    -webkit-backdrop-filter: blur(24px) saturate(140%);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 22px;
    overflow: hidden;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
}

[data-testid="stColumn"]:has(.col-glass-marker) {
    padding: 2rem 2rem !important;
}

/* 빛 반사 오버레이 (커서 추적) */
.glass::before,
[data-testid="stColumn"]:has(.col-glass-marker)::before {
    content: '';
    position: absolute;
    inset: 0;
    background: radial-gradient(
        520px circle at var(--mx, -300px) var(--my, -300px),
        rgba(255, 255, 255, 0.10),
        rgba(255, 255, 255, 0.025) 28%,
        transparent 60%
    );
    pointer-events: none;
    border-radius: inherit;
    z-index: 0;
    transition: opacity 0.2s ease;
}

/* 상단 미세 라이트 라인 */
.glass::after,
[data-testid="stColumn"]:has(.col-glass-marker)::after {
    content: '';
    position: absolute;
    top: 0; left: 14%; right: 14%;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.22), transparent);
    pointer-events: none;
    z-index: 1;
}

[data-testid="stColumn"]:has(.col-glass-marker) > * {
    position: relative;
    z-index: 1;
}

.col-glass-marker { display: none; }

/* === HERO === */
.hero { padding: 2.6rem 2.8rem; margin-bottom: 1.4rem; }
.hero h1 {
    color: #fff !important;
    font-size: 2.05rem;
    font-weight: 700;
    margin: 0;
    letter-spacing: -0.035em;
    position: relative; z-index: 1;
}
.hero p {
    color: rgba(255,255,255,0.5) !important;
    font-size: 0.92rem;
    margin: 0.45rem 0 0 0 !important;
    font-weight: 400;
    letter-spacing: 0.015em;
    position: relative; z-index: 1;
}

/* === 섹션 라벨 === */
p.section-label, .section-label {
    color: rgba(255,255,255,0.42) !important;
    font-size: 0.7rem !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: 0.18em;
    margin: 0 0 1.4rem 0 !important;
}

/* === 기본 텍스트 === */
.main h1, .main h2, .main h3, .main h4 {
    color: #fff !important;
    letter-spacing: -0.02em;
}

/* === 슬라이더 === */
.stSlider { margin-bottom: 0.4rem; }
.stSlider label, .stSlider label p {
    color: rgba(255,255,255,0.72) !important;
    font-weight: 500 !important;
    font-size: 0.86rem !important;
    letter-spacing: 0.01em;
}
.stSlider [data-baseweb="slider"] > div {
    background: rgba(255,255,255,0.08) !important;
}
.stSlider [role="slider"] {
    background: #fff !important;
    border: none !important;
    box-shadow: 0 2px 10px rgba(0,0,0,0.5), 0 0 0 1px rgba(255,255,255,0.2) !important;
}
.stSlider [data-baseweb="slider"] > div > div {
    background: rgba(255,255,255,0.85) !important;
}
.stSlider [data-testid="stTickBar"] *,
.stSlider [data-testid="stTickBarMin"],
.stSlider [data-testid="stTickBarMax"] {
    color: rgba(255,255,255,0.28) !important;
    font-size: 0.7rem !important;
}

/* === 버튼 === */
.stButton > button {
    background: rgba(255,255,255,0.09) !important;
    backdrop-filter: blur(20px);
    color: #fff !important;
    border: 1px solid rgba(255,255,255,0.16) !important;
    padding: 0.95rem 2rem !important;
    border-radius: 14px !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    width: 100% !important;
    letter-spacing: 0.025em;
    box-shadow: 0 4px 14px rgba(0,0,0,0.25);
    transition: all 0.25s ease !important;
}
.stButton > button:hover {
    background: rgba(255,255,255,0.16) !important;
    border-color: rgba(255,255,255,0.28) !important;
    transform: translateY(-1px);
}
.stButton > button:focus {
    box-shadow: 0 0 0 2px rgba(255,255,255,0.1) !important;
}

/* === 사이드바 === */
section[data-testid="stSidebar"] {
    background: rgba(8, 9, 11, 0.85) !important;
    backdrop-filter: blur(24px);
    -webkit-backdrop-filter: blur(24px);
    border-right: 1px solid rgba(255,255,255,0.06);
}
section[data-testid="stSidebar"] * { color: rgba(255,255,255,0.82) !important; }
section[data-testid="stSidebar"] h3 {
    font-size: 0.7rem !important;
    font-weight: 700 !important;
    text-transform: uppercase;
    letter-spacing: 0.16em;
    color: rgba(255,255,255,0.42) !important;
    margin-top: 1.8rem !important;
}
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] li {
    font-size: 0.85rem !important;
    line-height: 1.65 !important;
    color: rgba(255,255,255,0.7) !important;
}
section[data-testid="stSidebar"] strong { color: #fff !important; }
section[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.06) !important; }

/* === 결과 표시 === */
.result { padding: 2.2rem 1.5rem 1.5rem 1.5rem; text-align: center; }
.result-label {
    color: rgba(255,255,255,0.45) !important;
    font-size: 0.68rem !important;
    text-transform: uppercase;
    letter-spacing: 0.2em;
    font-weight: 600;
    margin: 0 !important;
}
.result-value {
    color: #fff !important;
    font-size: 3.4rem !important;
    font-weight: 800 !important;
    margin: 0.7rem 0 0.25rem 0 !important;
    letter-spacing: -0.045em;
    line-height: 1;
}
.result-sub {
    color: rgba(255,255,255,0.38) !important;
    font-size: 0.78rem !important;
    margin: 0 !important;
    letter-spacing: 0.06em;
}

/* === 메트릭 행 === */
.metric { text-align: center; padding: 0.6rem 0.3rem; }
.metric-icon { font-size: 1.15rem; opacity: 0.65; }
.metric-value {
    color: #fff !important;
    font-size: 1.1rem;
    font-weight: 700;
    margin-top: 0.3rem;
    letter-spacing: -0.02em;
}
.metric-label {
    color: rgba(255,255,255,0.38) !important;
    font-size: 0.62rem;
    text-transform: uppercase;
    letter-spacing: 0.14em;
    margin-top: 0.15rem;
}

.soft-divider {
    height: 1px;
    background: rgba(255,255,255,0.06);
    margin: 1.6rem 0;
}

/* === 빈 상태 === */
.empty { padding: 2.8rem 2rem; text-align: center; }
.empty-icon { font-size: 2rem; opacity: 0.32; }
.empty p {
    color: rgba(255,255,255,0.38) !important;
    margin: 0.85rem 0 0 0 !important;
    font-size: 0.85rem;
}

/* === 알럿 === */
[data-testid="stAlert"] {
    background: rgba(255,255,255,0.04) !important;
    backdrop-filter: blur(20px);
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 12px !important;
    padding: 0.75rem 1rem !important;
    margin-top: 0.6rem !important;
}
[data-testid="stAlert"] * {
    color: rgba(255,255,255,0.85) !important;
    font-size: 0.85rem !important;
}

/* === 프로그레스 === */
.stProgress { margin-top: 0.5rem; }
.stProgress > div > div > div > div { background: rgba(255,255,255,0.7) !important; }
.stProgress > div > div > div { background: rgba(255,255,255,0.06) !important; height: 4px !important; }

/* Streamlit 메뉴/푸터 숨김 */
#MainMenu, footer, [data-testid="stToolbar"] { visibility: hidden; }

/* 푸터 */
.footer {
    text-align: center;
    color: rgba(255,255,255,0.25);
    padding: 1.5rem 0 0.5rem 0;
    font-size: 0.75rem;
    letter-spacing: 0.08em;
}
</style>
""", unsafe_allow_html=True)

# ===== JS: 커서 추적 빛 반사 + 토마토 인터랙션 =====
components.html("""
<script>
(function() {
    const doc = window.parent.document;

    // ---- 커서 추적 Specular Highlight ----
    let rafId = null;
    let lastE = null;

    function updateHighlights() {
        if (!lastE) { rafId = null; return; }
        const e = lastE;
        const els = doc.querySelectorAll('.glass, [data-testid="stColumn"]');
        els.forEach(el => {
            if (el.matches('[data-testid="stColumn"]') && !el.querySelector('.col-glass-marker')) return;
            const rect = el.getBoundingClientRect();
            el.style.setProperty('--mx', (e.clientX - rect.left) + 'px');
            el.style.setProperty('--my', (e.clientY - rect.top) + 'px');
        });
        rafId = null;
    }

    if (!doc._specularBound) {
        doc.addEventListener('mousemove', (e) => {
            lastE = e;
            if (!rafId) rafId = requestAnimationFrame(updateHighlights);
        });
        doc._specularBound = true;
    }

    // ---- 토마토 플레이그라운드 ----
    if (doc.getElementById('tomato-playground')) return;

    const layer = doc.createElement('div');
    layer.id = 'tomato-playground';
    layer.style.cssText = [
        'position: fixed', 'top: 0', 'left: 0',
        'width: 100vw', 'height: 100vh',
        'pointer-events: none',
        'z-index: 1',
        'overflow: hidden'
    ].join(';');
    doc.body.appendChild(layer);

    function rand(a, b) { return a + Math.random() * (b - a); }

    function spawnTomato() {
        const t = doc.createElement('div');
        t.textContent = '🍅';
        const size = rand(34, 50);
        t.style.cssText = [
            'position: absolute',
            'left: ' + rand(3, 92) + 'vw',
            'top: ' + rand(8, 88) + 'vh',
            'font-size: ' + size + 'px',
            'pointer-events: auto',
            'cursor: pointer',
            'user-select: none',
            'opacity: 0.7',
            'filter: drop-shadow(0 4px 12px rgba(0,0,0,0.5))',
            'will-change: transform, opacity',
            'transition: transform 0.2s ease, opacity 0.2s ease'
        ].join(';');

        // 잔잔히 떠다니는 키프레임
        const kf = [];
        let rot = 0;
        for (let k = 0; k <= 6; k++) {
            rot += rand(180, 360) * (Math.random() < 0.5 ? -1 : 1);
            kf.push({
                transform: 'translate(' + rand(-150, 150) + 'px,' + rand(-100, 100) + 'px) rotate(' + rot + 'deg)'
            });
        }
        kf.push({ transform: kf[0].transform });
        t.animate(kf, {
            duration: rand(32000, 48000),
            iterations: Infinity,
            easing: 'ease-in-out'
        });

        t.addEventListener('mouseenter', () => {
            t.style.transform = 'scale(1.18)';
            t.style.opacity = '1';
        });
        t.addEventListener('mouseleave', () => {
            t.style.transform = 'scale(1)';
            t.style.opacity = '0.7';
        });

        t.addEventListener('click', () => {
            const rect = t.getBoundingClientRect();
            explode(rect.left + rect.width/2, rect.top + rect.height/2, size);
            t.remove();
            setTimeout(spawnTomato, rand(900, 1800));
        });

        layer.appendChild(t);
    }

    function explode(x, y, baseSize) {
        // 빨간 과육 파편
        for (let i = 0; i < 14; i++) {
            const p = doc.createElement('div');
            const psize = rand(6, 16);
            const colors = ['#e53935','#c62828','#ff5252','#d32f2f','#b71c1c'];
            p.style.cssText = [
                'position: fixed',
                'left: ' + x + 'px', 'top: ' + y + 'px',
                'width: ' + psize + 'px', 'height: ' + psize + 'px',
                'background: ' + colors[Math.floor(Math.random()*colors.length)],
                'border-radius: ' + rand(40,50) + '% ' + rand(40,50) + '% ' + rand(40,50) + '% ' + rand(40,50) + '%',
                'pointer-events: none',
                'z-index: 9999',
                'box-shadow: 0 2px 6px rgba(180,0,0,0.5), inset 1px 1px 2px rgba(255,255,255,0.4)',
                'will-change: transform, opacity'
            ].join(';');
            doc.body.appendChild(p);

            const angle = (Math.PI * 2 * i) / 14 + rand(-0.3, 0.3);
            const vel = rand(80, 220);
            const dx = Math.cos(angle) * vel;
            const dyUp = Math.sin(angle) * vel - rand(40, 120);
            const dyDown = dyUp + rand(220, 420);

            p.animate([
                { transform: 'translate(0,0) rotate(0deg)', opacity: 1 },
                { transform: 'translate(' + (dx*0.5) + 'px,' + dyUp + 'px) rotate(' + rand(-180,180) + 'deg)', opacity: 1, offset: 0.4 },
                { transform: 'translate(' + dx + 'px,' + dyDown + 'px) rotate(' + rand(-360,360) + 'deg)', opacity: 0 }
            ], {
                duration: rand(900, 1300),
                easing: 'cubic-bezier(0.25, 0.8, 0.4, 1)',
                fill: 'forwards'
            });
            setTimeout(() => p.remove(), 1400);
        }

        // 노란 씨앗
        for (let i = 0; i < 8; i++) {
            const s = doc.createElement('div');
            s.style.cssText = [
                'position: fixed',
                'left: ' + x + 'px', 'top: ' + y + 'px',
                'width: 5px', 'height: 7px',
                'background: #fff59d',
                'border-radius: 50%',
                'pointer-events: none',
                'z-index: 9999',
                'box-shadow: 0 1px 3px rgba(0,0,0,0.3)'
            ].join(';');
            doc.body.appendChild(s);
            const angle = Math.random() * Math.PI * 2;
            const vel = rand(60, 180);
            s.animate([
                { transform: 'translate(0,0)', opacity: 1 },
                { transform: 'translate(' + (Math.cos(angle)*vel) + 'px,' + (Math.sin(angle)*vel + 250) + 'px)', opacity: 0 }
            ], { duration: rand(900, 1200), easing: 'cubic-bezier(0.3, 0.7, 0.5, 1)', fill: 'forwards' });
            setTimeout(() => s.remove(), 1300);
        }

        // 즙 플래시
        const splash = doc.createElement('div');
        splash.style.cssText = [
            'position: fixed',
            'left: ' + (x - baseSize/2) + 'px', 'top: ' + (y - baseSize/2) + 'px',
            'width: ' + baseSize + 'px', 'height: ' + baseSize + 'px',
            'background: radial-gradient(circle, rgba(229,57,53,0.5), transparent 70%)',
            'border-radius: 50%',
            'pointer-events: none',
            'z-index: 9998'
        ].join(';');
        doc.body.appendChild(splash);
        splash.animate([
            { transform: 'scale(0.3)', opacity: 1 },
            { transform: 'scale(2.5)', opacity: 0 }
        ], { duration: 500, easing: 'ease-out', fill: 'forwards' });
        setTimeout(() => splash.remove(), 550);
    }

    for (let i = 0; i < 6; i++) spawnTomato();
})();
</script>
""", height=0)

# ===== HERO =====
st.markdown("""
<div class="glass hero">
    <h1>방울토마토 착과율 예측</h1>
    <p>Smart Farm Environment AI · Random Forest Regressor</p>
</div>
""", unsafe_allow_html=True)

# ===== SIDEBAR =====
with st.sidebar:
    st.markdown("### Project")
    st.markdown("""
**방울토마토 재배 최적 환경 예측**

경기도 스마트팜 시설원예 생육 데이터를 기반으로 한 머신러닝 모델입니다.
    """)

    st.markdown("### Model")
    st.markdown("""
- Random Forest Regressor
- Features · 내부온도, 내부습도, 지온
- Target · 착과율 (%)
    """)

    st.markdown("### Optimal Range")
    st.markdown("""
- 내부온도 · **24℃**
- 내부습도 · **88–100%**
- 지온 · **25℃**
    """)

    st.markdown("### Easter Egg")
    st.markdown("배경의 토마토를 클릭해 보세요.")

# ===== MAIN GRID =====
col1, col2 = st.columns([1.3, 1], gap="medium")

with col1:
    st.markdown('<div class="col-glass-marker"></div>', unsafe_allow_html=True)
    st.markdown('<p class="section-label">Environment Variables</p>', unsafe_allow_html=True)

    temp = st.slider("내부온도 (℃)", 10.0, 40.0, 24.0, 0.1)
    humidity = st.slider("내부습도 (%)", 30.0, 100.0, 80.0, 0.1)
    soil_temp = st.slider("지온 (℃)", 10.0, 35.0, 25.0, 0.1)

    st.markdown('<div class="soft-divider"></div>', unsafe_allow_html=True)
    st.markdown('<p class="section-label">Current Input</p>', unsafe_allow_html=True)

    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(f"""
        <div class="metric">
            <div class="metric-icon">🌡️</div>
            <div class="metric-value">{temp}℃</div>
            <div class="metric-label">내부온도</div>
        </div>
        """, unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class="metric">
            <div class="metric-icon">💧</div>
            <div class="metric-value">{humidity}%</div>
            <div class="metric-label">내부습도</div>
        </div>
        """, unsafe_allow_html=True)
    with m3:
        st.markdown(f"""
        <div class="metric">
            <div class="metric-icon">🌱</div>
            <div class="metric-value">{soil_temp}℃</div>
            <div class="metric-label">지온</div>
        </div>
        """, unsafe_allow_html=True)

with col2:
    st.markdown('<div class="col-glass-marker"></div>', unsafe_allow_html=True)
    st.markdown('<p class="section-label">Prediction</p>', unsafe_allow_html=True)

    predict_btn = st.button("착과율 예측하기")

    if predict_btn:
        model = joblib.load("tpm.pkl")
        input_data = pd.DataFrame(
            [[temp, humidity, soil_temp]],
            columns=['내부온도', '내부습도', '지온']
        )
        prediction = model.predict(input_data)[0]

        st.markdown(f"""
        <div class="result">
            <p class="result-label">Predicted</p>
            <h2 class="result-value">{prediction:.1f}%</h2>
            <p class="result-sub">착과율</p>
        </div>
        """, unsafe_allow_html=True)

        st.progress(min(prediction / 100, 1.0))

        if prediction >= 80:
            st.success("매우 우수한 재배 환경입니다.")
        elif prediction >= 60:
            st.info("양호한 재배 환경입니다.")
        elif prediction >= 40:
            st.warning("환경 개선이 필요합니다.")
        else:
            st.error("재배 환경을 크게 개선해야 합니다.")
    else:
        st.markdown("""
        <div class="empty">
            <div class="empty-icon">🍅</div>
            <p>환경 변수를 조정한 후<br>예측 버튼을 눌러주세요</p>
        </div>
        """, unsafe_allow_html=True)

# ===== FOOTER =====
st.markdown("""
<div class="footer">
    BANGUL · TOMATO YIELD PREDICTION · POWERED BY RANDOM FOREST
</div>
""", unsafe_allow_html=True)
