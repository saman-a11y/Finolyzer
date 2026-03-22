import streamlit as st

def inject_custom_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;800&display=swap');

    /* 1. HERO SECTION & PARALLAX BACKGROUND */
    .stApp {
        background-color: #050810 !important;
        background-image: 
            radial-gradient(at 0% 0%, rgba(30, 27, 75, 1) 0px, transparent 50%),
            radial-gradient(at 100% 100%, rgba(15, 23, 42, 1) 0px, transparent 50%),
            url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%239C92AC' fill-opacity='0.05'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E") !important;
        animation: parallaxMove 60s linear infinite;
        font-family: 'Inter', sans-serif !important;
        color: #F8FAFC !important;
    }

    @keyframes parallaxMove {
        0% { background-position: 0 0, 0 0, 0 0; }
        100% { background-position: 1000px 500px, -500px 1000px, 100px 100px; }
    }

    /* Animated Heading */
    .hero-heading {
        font-size: 3rem;
        font-weight: 800;
        text-align: center;
        background: linear-gradient(135deg, #A8C0FF 0%, #3f2b96 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: glow 3s ease-in-out infinite alternate;
        margin-bottom: 0.2rem;
    }
    .hero-subtitle {
        text-align: center;
        font-size: 1.2rem;
        color: #94A3B8;
        margin-bottom: 2rem;
    }
    @keyframes glow {
        from { text-shadow: 0 0 10px rgba(168, 192, 255, 0.2); }
        to { text-shadow: 0 0 20px rgba(168, 192, 255, 0.6); }
    }

    /* 2. CINEMATIC 3D HOVER CARDS */
    .glass, div[data-testid="stMetric"], div[data-testid="stExpander"], div.stAlert {
        background: rgba(255, 255, 255, 0.03) !important;
        backdrop-filter: blur(16px) !important;
        -webkit-backdrop-filter: blur(16px) !important;
        border-radius: 16px !important;
        padding: 24px !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        margin-bottom: 24px !important;
        position: relative !important;
        overflow: hidden !important;
        transition: transform 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275), box-shadow 0.4s ease !important;
        transform-style: preserve-3d !important;
        animation: fadeInUp 0.6s cubic-bezier(0.23, 1, 0.32, 1) forwards !important;
    }

    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    /* The spotlight injected by JS */
    .glass::before, div[data-testid="stMetric"]::before, div[data-testid="stExpander"]::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0; bottom: 0;
        background: radial-gradient(800px circle at var(--mouse-x, 0) var(--mouse-y, 0), rgba(255,255,255,0.06), transparent 40%);
        z-index: 0;
        pointer-events: none;
        opacity: 0;
        transition: opacity 0.5s;
    }

    .glass:hover::before, div[data-testid="stMetric"]:hover::before, div[data-testid="stExpander"]:hover::before {
        opacity: 1;
    }

    .glass:hover, div[data-testid="stMetric"]:hover, div[data-testid="stExpander"]:hover {
        transform: translateY(-8px) scale(1.02) !important;
        box-shadow: 0 20px 40px rgba(0,0,0,0.6), 0 0 20px rgba(124, 58, 237, 0.2) !important;
        border: 1px solid rgba(124, 58, 237, 0.4) !important;
    }

    /* Text inside metrics */
    div[data-testid="stMetricLabel"] label {
        color: #94A3B8 !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #F8FAFC !important;
        font-size: 2.5rem !important;
        font-weight: 700 !important;
        position: relative;
        z-index: 10;
    }

    /* 3. FLOATING SIDEBAR */
    section[data-testid="stSidebar"] {
        background: rgba(15, 23, 42, 0.4) !important;
        backdrop-filter: blur(20px) !important;
        margin: 1rem !important;
        border-radius: 20px !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        box-shadow: 20px 0 40px rgba(0,0,0,0.5) !important;
    }
    
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    
    footer {display: none !important;}

    /* 4. MICRO INTERACTIONS - Buttons */
    button[kind="primary"] {
        background: linear-gradient(90deg, #4F46E5 0%, #7C3AED 100%) !important;
        border: none !important;
        border-radius: 8px !important;
        color: white !important;
        font-weight: 600 !important;
        padding: 10px 20px !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(124, 58, 237, 0.3) !important;
    }
    button[kind="primary"]:hover {
        transform: translateY(-2px) scale(1.05) !important;
        box-shadow: 0 8px 25px rgba(124, 58, 237, 0.5) !important;
    }

    /* 5. TABS STYLING */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        background: rgba(255, 255, 255, 0.02);
        padding: 10px 20px;
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        border-radius: 8px;
        padding: 0 20px;
        color: #94A3B8;
        transition: all 0.3s;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(255, 255, 255, 0.1) !important;
        color: #F8FAFC !important;
    }

    /* File Display Upgrade Badges */
    .badge-qtr {
        background: rgba(79, 70, 229, 0.2);
        color: #A5B4FC;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 8px;
        border: 1px solid rgba(79, 70, 229, 0.3);
    }
    .badge-cat {
        background: rgba(16, 185, 129, 0.2);
        color: #6EE7B7;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
        border: 1px solid rgba(16, 185, 129, 0.3);
    }
    
    /* Loading Skeleton Override */
    .skeleton-loader {
        height: 10px;
        width: 100%;
        background: linear-gradient(90deg, rgba(255,255,255,0.05) 25%, rgba(124, 58, 237, 0.4) 50%, rgba(255,255,255,0.05) 75%);
        background-size: 200% 100%;
        animation: load 1.5s infinite;
        border-radius: 8px;
        margin: 20px 0;
    }
    @keyframes load {
        0% { background-position: 200% 0; }
        100% { background-position: -200% 0; }
    }
    </style>
    """, unsafe_allow_html=True)

def inject_js():
    st.components.v1.html("""
    <script>
    // 1. Dynamic Spotlight Effect & 3D Tilt tracking
    document.addEventListener("mousemove", function(e) {
        const cards = window.parent.document.querySelectorAll('.glass, div[data-testid="stMetric"], div[data-testid="stExpander"]');
        cards.forEach(card => {
            const rect = card.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;

            // Custom properties for the CSS radial background
            card.style.setProperty('--mouse-x', `${x}px`);
            card.style.setProperty('--mouse-y', `${y}px`);

            // Gentle cinematic 3D tilt
            const centerX = rect.width / 2;
            const centerY = rect.height / 2;
            const rotateX = -(y - centerY) / 40;
            const rotateY = (x - centerX) / 40;
            
            card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale3d(1.02, 1.02, 1.02)`;
        });
    });

    // Reset transform when mouse leaves
    document.addEventListener("mouseout", function(e) {
         const cards = window.parent.document.querySelectorAll('.glass, div[data-testid="stMetric"], div[data-testid="stExpander"]');
         cards.forEach(card => {
             card.style.transform = `perspective(1000px) rotateX(0deg) rotateY(0deg) scale3d(1, 1, 1)`;
         });
    });

    // 2. Animated KPI Count-Up
    setTimeout(() => {
        const metrics = window.parent.document.querySelectorAll('div[data-testid="stMetricValue"]');
        metrics.forEach(metric => {
            const targetStr = metric.innerText;
            const targetNum = parseInt(targetStr);
            if (!isNaN(targetNum) && targetNum > 0) {
                let start = 0;
                const duration = 1500;
                const increment = targetNum / (duration / 16);
                
                const animate = () => {
                    start += increment;
                    if(start < targetNum) {
                        metric.innerText = Math.floor(start);
                        requestAnimationFrame(animate);
                    } else {
                        metric.innerText = targetStr;
                    }
                };
                requestAnimationFrame(animate);
            }
        });
    }, 1500); // Wait for Streamlit to render metrics
    </script>
    """, height=0, width=0)

def render_hero():
    st.markdown("""
    <div style="margin-top: 2rem;">
        <h1 class="hero-heading">AI-Powered Financial Intelligence Platform</h1>
        <p class="hero-subtitle">Institutional-grade structural analysis of Indian filings</p>
    </div>
    """, unsafe_allow_html=True)
