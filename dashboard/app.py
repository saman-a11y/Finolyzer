import streamlit as st
import os
import shutil
import re
import textwrap
import pandas as pd
from datetime import datetime
from dateutil.relativedelta import relativedelta
from io import BytesIO
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE CONFIG (MUST BE FIRST) ---
st.set_page_config(
    page_title="Finolyzer Pro | Intelligence Platform",
    page_icon="⚡️",
    layout="wide"
)

# Local imports
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from pipeline.download_pipeline import FinanceAnalyzerPipeline
from dashboard.styles import inject_custom_css, inject_js, render_hero

# Inject global styles and animations
inject_custom_css()
inject_js()

# --- HELPER FUNCTIONS ---
def generate_daily_brief(df):
    if df.empty:
        return "No filings available for a briefing today."
        
    total = len(df)
    growth_count = 0
    decline_count = 0
    
    # Quick scan over the dataset
    for _, r in df.iterrows():
        summary = generate_summary(r.get('pdf_text', ''))
        if "Up" in summary['revenue'] or "Up" in summary['profit']:
            growth_count += 1
        elif "Down" in summary['revenue'] or "Down" in summary['profit']:
            decline_count += 1
            
    trend_sentence = "Market is stable with mixed signals."
    if growth_count > decline_count:
        trend_sentence = "Overall momentum leans positive, showing sectoral strength."
    elif decline_count > growth_count:
        trend_sentence = "Cautious environment with noticeable margin or revenue pressures."

    return f"**{total} companies** reported results or updates. **{growth_count}** showed internal growth signals, while **{decline_count}** exhibited declines. {trend_sentence}"

def generate_summary(text: str):
    if not text:
        return {"revenue": "Unknown", "profit": "Unknown", "highlights": [], "tone": "Neutral", "confidence": "Low", "overall": "No financial signals detected."}
        
    text_lower = text.lower()
    
    # 1. Expanded Revenue Extraction
    revenue = "Unknown ⚪️"
    if re.search(r'(revenue|sales|topline|income).{0,50}(grew|increase|jump|rose|up\s|higher|growth|expand)', text_lower):
        revenue = "Up 🟢"
    elif re.search(r'(revenue|sales|topline|income).{0,50}(decline|decrease|drop|fell|down|lower|contract|weak)', text_lower):
        revenue = "Down 🔴"
        
    # 2. Expanded Profit / Margin Extraction
    profit = "Unknown ⚪️"
    if re.search(r'(profit|pat|ebitda|margin|bottomline|earnings).{0,50}(grew|increase|jump|rose|up|improve|expand|growth)', text_lower):
        profit = "Up 🟢"
    elif re.search(r'(profit|pat|ebitda|margin|bottomline|earnings).{0,50}(decline|decrease|drop|fell|down|contract|pressure|hit)', text_lower):
        profit = "Down 🔴"
        
    # 3. Strict Tone / Sentiment Scoring
    positive_words = len(re.findall(r'(strong|robust|record|momentum|optimistic|confident|resilient|growth|win|excellent)', text_lower))
    cautious_words = len(re.findall(r'(cautious|headwinds|pressure|challenging|muted|slowdown|weak|decline|impacted|volatility)', text_lower))
    
    tone = "Neutral ⚪️"
    if positive_words > cautious_words + 1:
        tone = "Positive 🟢"
    elif cautious_words > positive_words + 1:
        tone = "Cautious 🟡"
    elif cautious_words > positive_words + 4:
        tone = "Negative 🔴"

    # 4. Smart Percentage / Highlights Extraction
    highlights = []
    has_numbers = False
    sentences = re.split(r'[.!?\n]', text)
    for s in sentences:
        s_clean = s.strip()
        if 20 < len(s_clean) < 200:
            if re.search(r'\d+(?:\.\d+)?%', s_clean):
                has_numbers = True
                if len(highlights) < 3:
                    highlights.append(" ".join(s_clean.split()))
            elif ('deal' in s_clean.lower() or 'launch' in s_clean.lower() or 'guidance' in s_clean.lower()) and len(highlights) < 3:
                highlights.append(" ".join(s_clean.split()))

    # 5. Confidence Score Generator
    confidence = "Low"
    if has_numbers and (revenue != "Unknown ⚪️" or profit != "Unknown ⚪️"):
        confidence = "High"
    elif revenue != "Unknown ⚪️" or profit != "Unknown ⚪️" or tone != "Neutral ⚪️":
        confidence = "Medium"

    # 6. Final Insight Compiler
    if revenue == "Up 🟢" and profit == "Up 🟢":
        overall = "Strong quarter with positive top-line growth and expanding margins."
    elif revenue == "Up 🟢" and profit == "Down 🔴":
        overall = "Revenue growth achieved, but margin pressures impacted profitability."
    elif revenue == "Down 🔴" and profit == "Down 🔴":
        overall = "Challenging timeframe marked by broad declines in both revenue and profit metrics."
    elif revenue == "Unknown ⚪️" and profit == "Unknown ⚪️":
        overall = "Weak signals. Routine update with no explicit directional financial data."
    else:
        overall = "Mixed financial signals with stable but cautious operational performance."

    return {
        "revenue": revenue,
        "profit": profit,
        "highlights": highlights if highlights else ["Routine operational/compliance update.", "No major numerical highlights explicitly extracted."],
        "tone": tone,
        "confidence": confidence,
        "overall": overall
    }
def get_zip_buffer(output_dir, symbol):
    shutil.make_archive(os.path.join("/tmp", f"{symbol}_financials"), 'zip', output_dir)
    with open(os.path.join("/tmp", f"{symbol}_financials.zip"), "rb") as f:
        return f.read()

# --- STATE INIT ---
if "pipeline_data" not in st.session_state:
    st.session_state.pipeline_data = None

if "current_symbol" not in st.session_state:
    st.session_state.current_symbol = None

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("## ⚙️ Configuration")

    symbol_input = st.text_input("Stock Symbol", "RELIANCE").strip().upper()

    default_to = datetime.now()
    default_from = default_to - relativedelta(months=6)

    from_date_input = st.date_input("From Date", default_from)
    to_date_input = st.date_input("To Date", default_to)

    fetch_btn = st.button(
        "🚀 Fetch and Analyze Data",
        type="primary",
        use_container_width=True
    )

    st.markdown("---")

    status_text = st.empty()
    progress_bar = st.progress(0)

# --- PIPELINE RUN ---
if fetch_btn and symbol_input:
    # Trigger Cinematic Loading Skeleton
    skeleton_html = """
    <div>
        <div class="skeleton-loader" style="height: 120px;"></div>
        <div class="skeleton-loader" style="height: 300px;"></div>
    </div>
    """
    loader_placeholder = st.empty()
    loader_placeholder.markdown(skeleton_html, unsafe_allow_html=True)
    
    pipeline = FinanceAnalyzerPipeline(base_dir="./")

    from_str = from_date_input.strftime("%d-%m-%Y")
    to_str = to_date_input.strftime("%d-%m-%Y")

    def ui_callback(msg, pct):
        status_text.text(msg)
        progress_bar.progress(pct)

    with st.spinner(f"Analyzing {symbol_input} filings..."):
        result = pipeline.run_pipeline(symbol_input, from_str, to_str, ui_callback)

        st.session_state.pipeline_data = result
        st.session_state.current_symbol = symbol_input
        
    loader_placeholder.empty()

# --- MAIN DASHBOARD ---
render_hero()

data = st.session_state.pipeline_data

if not data:
    st.info("👈 Please configure your search in the sidebar and click 'Fetch and Analyze Data'.")
elif data["status"] != "success":
    st.error(data.get("message", "Failed to run pipeline."))
else:
    processed = data.get("data", [])
    processed_count = data.get("processed_count", 0)
    symbol = st.session_state.current_symbol

    if processed_count == 0:
        st.warning(f"No relevant financial documents found for {symbol} in this date range.")
    else:
        df = pd.DataFrame(processed)

        unique_quarters = df['quarter'].nunique()
        latest_quarter = df['quarter'].max()

            # --- METRICS & BRIEF ---
        st.markdown('<div class="glass">', unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Financial Filings", processed_count)
        col2.metric("Unique Categories", df['category'].nunique())
        col3.metric("Quarters Detected", unique_quarters)
        col4.metric("Latest Quarter", latest_quarter)
        
        st.markdown("<hr style='border:1px solid rgba(255,255,255,0.05); margin: 15px 0;'>", unsafe_allow_html=True)
        brief_text = generate_daily_brief(df)
        st.markdown(f"### ⚡ Daily Briefing<br><span style='color:#94A3B8; font-size: 1.1rem;'>{brief_text}</span>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # --- TABS ---
        t1, t2, t3, t4 = st.tabs(["📊 Analytics", "📋 Feed Explorer", "🧠 Smart Insights", "📁 Export"])

        chart_bg = "rgba(0,0,0,0)"

        # --- ANALYTICS ---
        with t1:
            st.markdown('<div class="glass">', unsafe_allow_html=True)
            st.markdown("### Executive Summary")
            c1, c2 = st.columns(2)

            with c1:
                cat_counts = df['category'].value_counts().reset_index()
                cat_counts.columns = ['Category', 'Count']
                fig_pie = px.pie(cat_counts, names='Category', values='Count', color_discrete_sequence=px.colors.sequential.Purp)
                fig_pie.update_layout(paper_bgcolor=chart_bg, plot_bgcolor=chart_bg)
                st.plotly_chart(fig_pie, use_container_width=True)

            with c2:
                q_counts = df['quarter'].value_counts().reset_index()
                q_counts.columns = ['Quarter', 'Filings']
                q_counts = q_counts.sort_values('Quarter')
                fig_bar = px.bar(q_counts, x='Quarter', y='Filings', color='Quarter', color_discrete_sequence=px.colors.diverging.Tealrose)
                fig_bar.update_layout(paper_bgcolor=chart_bg, plot_bgcolor=chart_bg)
                st.plotly_chart(fig_bar, use_container_width=True)

            st.markdown('</div>', unsafe_allow_html=True)

        # --- FEED ---
        with t2:
            st.markdown('<div class="glass">', unsafe_allow_html=True)
            st.markdown("### 🗂️ Document Feed")

            row1_col1, row1_col2, row1_col3 = st.columns(3)
            q_filter = row1_col1.multiselect("Quarter", sorted(df['quarter'].unique()))
            c_filter = row1_col2.multiselect("Category", df['category'].unique())
            search_q = row1_col3.text_input("Refine Search...")

            f_df = df.copy()
            if q_filter: f_df = f_df[f_df['quarter'].isin(q_filter)]
            if c_filter: f_df = f_df[f_df['category'].isin(c_filter)]
            if search_q: f_df = f_df[f_df['title'].str.contains(search_q, case=False, na=False)]

            for _, r in f_df.iterrows():
                title_html = f"<span class='badge-qtr'>{r['quarter']}</span><span class='badge-cat'>{r['category'].replace('_', ' ').title()}</span> {r['title']}"
                with st.expander(r['title']):
                    st.markdown(title_html, unsafe_allow_html=True)
                    st.write(f"**Date:** {r.get('date')} | **File:** `{os.path.basename(r['path'])}`")
                    st.code(r.get('pdf_text', '')[:2000], language="text")

            st.markdown('</div>', unsafe_allow_html=True)

                # --- INSIGHTS ---
        with t3:
            st.markdown('<div class="glass">', unsafe_allow_html=True)
            st.markdown("### 🧬 Smart Analytics Panel")
            
            # Step 1: Cluster and aggregate duplicate filings by Quarter + Category
            grouped_df = df.groupby(['quarter', 'category']).agg({
                'pdf_text': lambda x: " ".join(x.dropna().astype(str))
            }).reset_index()

            # Step 2: Render single robust card per group
            for _, r in grouped_df.iterrows():
                summary = generate_summary(r['pdf_text'])
                
                # Dynamic conditional formatting
                rev_shade = "#10B981" if "Up" in summary['revenue'] else "#EF4444" if "Down" in summary['revenue'] else "#8B5CF6"
                prof_shade = "#10B981" if "Up" in summary['profit'] else "#EF4444" if "Down" in summary['profit'] else "#8B5CF6"
                tone_shade = "#10B981" if "Positive" in summary['tone'] else "#EF4444" if "Negative" in summary['tone'] else "#F59E0B" if "Cautious" in summary['tone'] else "#8B5CF6"
                tone_icon = "🟢" if "Positive" in summary['tone'] else "🔴" if "Negative" in summary['tone'] else "⚠️" if "Cautious" in summary['tone'] else "⚪"
                
                conf_shade = "#10B981" if summary['confidence'] == "High" else "#F59E0B" if summary['confidence'] == "Medium" else "#EF4444"
                
                # Render Premium Nested Insight Card
                card_html = textwrap.dedent(f"""
                <div style="background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; padding: 20px; margin-bottom: 20px;">
                    <h4 style="margin-top:0; color:#F8FAFC;">📄 {r['quarter']} | {r['category'].replace('_', ' ').title()}</h4>
                    
                    <div style="display: flex; gap: 20px; margin-bottom: 15px; flex-wrap: wrap;">
                        <div style="flex: 1; min-width: 120px;">
                            <span style="color: #94A3B8; font-size: 0.8rem; text-transform: uppercase;">Revenue Trend</span><br>
                            <span style="color: {rev_shade}; font-weight: bold;">{summary['revenue']}</span>
                        </div>
                        <div style="flex: 1; min-width: 120px;">
                            <span style="color: #94A3B8; font-size: 0.8rem; text-transform: uppercase;">Profit/Margin</span><br>
                            <span style="color: {prof_shade}; font-weight: bold;">{summary['profit']}</span>
                        </div>
                        <div style="flex: 1; min-width: 120px;">
                            <span style="color: #94A3B8; font-size: 0.8rem; text-transform: uppercase;">Mgmt Tone</span><br>
                            <span style="color: {tone_shade}; font-weight: bold;">{tone_icon} {summary['tone'].replace('🟢','').replace('🔴','').replace('🟡','').replace('⚪️','')}</span>
                        </div>
                        <div style="flex: 1; min-width: 120px; border-left: 1px solid rgba(255,255,255,0.1); padding-left: 15px;">
                            <span style="color: #94A3B8; font-size: 0.8rem; text-transform: uppercase;">AI Confidence</span><br>
                            <span style="color: {conf_shade}; font-weight: bold;">{summary['confidence']}</span>
                        </div>
                    </div>
                    
                    <div style="background: rgba(0,0,0,0.2); padding: 12px; border-radius: 8px; border-left: 4px solid #3B82F6; margin-bottom: 15px;">
                        <strong style="color: #E2E8F0;">Overall:</strong> <span style="color: #94A3B8;">{summary['overall']}</span>
                    </div>
                """)
                st.markdown(card_html, unsafe_allow_html=True)
                
                if summary['highlights']:
                    st.markdown("**Key Signals Detected:**")
                    for hl in summary['highlights']:
                        # Inject raw percentages with a subtle neon glow string replace
                        hl_glowing = re.sub(r'(\d+(?:\.\d+)?%)', r'<strong style="color: #38BDF8;">\1</strong>', hl)
                        st.markdown(f"<div style='border-left: 3px solid #7C3AED; padding-left: 10px; margin-bottom: 8px; color: #CBD5E1; font-style: italic;'>{hl_glowing}</div>", unsafe_allow_html=True)
                
                st.markdown("</div>", unsafe_allow_html=True)

            st.markdown('</div>', unsafe_allow_html=True)


        # --- EXPORT ---
        with t4:
            st.markdown('<div class="glass">', unsafe_allow_html=True)
            st.markdown("### ⚡️ Secure Download Terminal")

            zip_data = get_zip_buffer(data["output_dir"], symbol)

            st.download_button(
                "📦 Download ZIP",
                data=zip_data,
                file_name=f"{symbol}.zip",
                mime="application/zip",
                use_container_width=True
            )

            st.markdown('</div>', unsafe_allow_html=True)