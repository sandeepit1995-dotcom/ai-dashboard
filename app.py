import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from groq import Groq
import json
import io
from datetime import datetime

# ============== PAGE SETUP ==============
st.set_page_config(
    page_title="AI Dashboard Pro v7.0",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============== FIXED CSS - NO OVERLAPPING ==============
st.markdown("""
<style>
    /* ===== FONT - Only apply to our custom elements ===== */
    .custom-text, .main-header, .sub-header, .metric-label, 
    .metric-value, .metric-icon, .stats-number, .stats-label,
    .insight-text, .context-desc, .footer-text {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }
    
    /* ===== BACKGROUND ===== */
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #e8ecf1 100%);
    }
    
    /* ===== SIDEBAR ===== */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%) !important;
    }
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3,
    section[data-testid="stSidebar"] .stMarkdown li {
        color: #e0e0e0 !important;
    }
    section[data-testid="stSidebar"] .stTextInput input {
        background: rgba(255,255,255,0.1) !important;
        border: 1px solid rgba(255,255,255,0.2) !important;
        color: white !important;
    }
    section[data-testid="stSidebar"] .stSelectbox label,
    section[data-testid="stSidebar"] .stSlider label {
        color: #e0e0e0 !important;
    }
    
    /* ===== MAIN HEADER ===== */
    .main-header {
        font-size: 3.2rem;
        font-weight: 900;
        text-align: center;
        background: linear-gradient(135deg, #6366f1, #8b5cf6, #a855f7, #d946ef);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        padding: 1rem 0;
        letter-spacing: -2px;
        line-height: 1.2;
    }
    .sub-header {
        text-align: center;
        color: #64748b !important;
        font-size: 1.1rem;
        margin-bottom: 1.5rem;
        line-height: 1.5;
    }
    
    /* ===== METRIC CARDS ===== */
    .metric-purple {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        padding: 1.8rem 1.2rem;
        border-radius: 20px;
        color: white !important;
        text-align: center;
        box-shadow: 0 10px 30px rgba(99,102,241,0.3);
        margin-bottom: 1rem;
        position: relative;
        overflow: hidden;
    }
    .metric-emerald {
        background: linear-gradient(135deg, #059669 0%, #10b981 100%);
        padding: 1.8rem 1.2rem;
        border-radius: 20px;
        color: white !important;
        text-align: center;
        box-shadow: 0 10px 30px rgba(5,150,105,0.3);
        margin-bottom: 1rem;
        position: relative;
        overflow: hidden;
    }
    .metric-amber {
        background: linear-gradient(135deg, #d97706 0%, #f59e0b 100%);
        padding: 1.8rem 1.2rem;
        border-radius: 20px;
        color: white !important;
        text-align: center;
        box-shadow: 0 10px 30px rgba(217,119,6,0.3);
        margin-bottom: 1rem;
        position: relative;
        overflow: hidden;
    }
    .metric-rose {
        background: linear-gradient(135deg, #e11d48 0%, #f43f5e 100%);
        padding: 1.8rem 1.2rem;
        border-radius: 20px;
        color: white !important;
        text-align: center;
        box-shadow: 0 10px 30px rgba(225,29,72,0.3);
        margin-bottom: 1rem;
        position: relative;
        overflow: hidden;
    }
    .metric-cyan {
        background: linear-gradient(135deg, #0891b2 0%, #06b6d4 100%);
        padding: 1.8rem 1.2rem;
        border-radius: 20px;
        color: white !important;
        text-align: center;
        box-shadow: 0 10px 30px rgba(8,145,178,0.3);
        margin-bottom: 1rem;
        position: relative;
        overflow: hidden;
    }
    
    .metric-value {
        font-size: 2.2rem;
        font-weight: 800;
        color: white !important;
        position: relative;
        z-index: 1;
        line-height: 1.2;
    }
    .metric-label {
        font-size: 0.85rem;
        color: rgba(255,255,255,0.9) !important;
        margin-bottom: 0.5rem;
        font-weight: 500;
        position: relative;
        z-index: 1;
        text-transform: uppercase;
        letter-spacing: 1px;
        line-height: 1.3;
    }
    .metric-icon {
        font-size: 1.5rem;
        margin-bottom: 0.3rem;
        position: relative;
        z-index: 1;
        line-height: 1;
    }
    
    /* Metric card circle decoration */
    .metric-purple::before, .metric-emerald::before, 
    .metric-amber::before, .metric-rose::before, .metric-cyan::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -50%;
        width: 100%;
        height: 100%;
        background: rgba(255,255,255,0.08);
        border-radius: 50%;
        pointer-events: none;
    }
    
    /* ===== UPLOAD BOX ===== */
    .upload-box {
        border: 3px dashed #6366f1;
        border-radius: 25px;
        padding: 3rem 2rem;
        text-align: center;
        background: linear-gradient(135deg, rgba(99,102,241,0.05), rgba(139,92,246,0.05));
    }
    .upload-box h2 {
        color: #6366f1 !important;
        margin-bottom: 0.5rem;
    }
    .upload-box p {
        line-height: 1.6;
    }
    
    /* ===== FEATURE CARDS ===== */
    .feature-card {
        background: white;
        padding: 2rem 1.5rem;
        border-radius: 20px;
        text-align: center;
        border: 1px solid #e2e8f0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        min-height: 200px;
    }
    .feature-card h3 {
        color: #1e293b !important;
        font-size: 1.05rem;
        margin: 0.5rem 0;
    }
    .feature-card p {
        color: #64748b !important;
        font-size: 0.8rem;
        line-height: 1.4;
    }
    
    /* ===== CHART BOX ===== */
    .chart-box {
        background: white;
        border-radius: 20px;
        padding: 1.2rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.06);
        border: 1px solid #e2e8f0;
        margin-bottom: 1.5rem;
    }
    
    /* ===== INSIGHT BOX ===== */
    .insight-box {
        background: linear-gradient(135deg, rgba(5,150,105,0.08), rgba(16,185,129,0.08));
        border-left: 5px solid #10b981;
        padding: 1.2rem 1.5rem;
        border-radius: 0 15px 15px 0;
        margin: 0.8rem 0;
    }
    .insight-box .insight-text {
        color: #1e293b !important;
        font-size: 0.95rem;
        line-height: 1.5;
        margin: 0;
    }
    
    /* ===== CONTEXT BOX ===== */
    .context-box {
        background: linear-gradient(135deg, rgba(99,102,241,0.06), rgba(139,92,246,0.06));
        border: 2px solid #c4b5fd;
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    .context-box h4 {
        color: #6366f1 !important;
        margin-bottom: 0.5rem;
    }
    .context-desc {
        color: #64748b !important;
        font-size: 0.95rem;
        line-height: 1.5;
    }
    
    .context-hint {
        background: white;
        border-left: 4px solid #6366f1;
        padding: 1rem 1.2rem;
        border-radius: 0 12px 12px 0;
        margin: 0.8rem 0;
    }
    .context-hint strong {
        color: #1e293b !important;
    }
    .context-hint span, .context-hint br {
        color: #475569 !important;
        font-size: 0.9rem;
        line-height: 1.5;
    }
    
    /* ===== COLUMN CHIPS ===== */
    .column-chip {
        display: inline-block;
        padding: 0.35rem 0.9rem;
        border-radius: 20px;
        font-size: 0.78rem;
        margin: 0.25rem;
        font-weight: 500;
        color: white !important;
        line-height: 1.3;
        vertical-align: middle;
    }
    .chip-num {
        background: linear-gradient(135deg, #059669, #10b981);
    }
    .chip-text {
        background: linear-gradient(135deg, #d97706, #f59e0b);
    }
    
    /* ===== STATS BAR ===== */
    .stats-bar {
        background: white;
        border-radius: 15px;
        padding: 1.2rem 1.5rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        border: 1px solid #e2e8f0;
        margin: 1rem 0;
        display: flex;
        justify-content: space-around;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .stats-item {
        text-align: center;
        padding: 0.3rem 0.8rem;
    }
    .stats-number {
        font-size: 1.2rem;
        font-weight: 700;
        color: #6366f1 !important;
        line-height: 1.3;
        word-break: break-all;
    }
    .stats-label {
        font-size: 0.7rem;
        color: #94a3b8 !important;
        text-transform: uppercase;
        letter-spacing: 1px;
        line-height: 1.3;
    }
    
    /* ===== SUMMARY SECTION ===== */
    .summary-section {
        background: white;
        border-radius: 20px;
        padding: 1.5rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.06);
        border: 1px solid #e2e8f0;
    }
    
    /* ===== PROMPT HISTORY ===== */
    .prompt-history {
        background: rgba(255,255,255,0.08);
        border-left: 3px solid #8b5cf6;
        padding: 0.6rem 0.8rem;
        border-radius: 0 8px 8px 0;
        margin: 0.4rem 0;
        font-size: 0.8rem;
        color: #d1d5db !important;
        line-height: 1.4;
    }
    
    /* ===== STEP CARDS ===== */
    .step-card {
        background: white;
        padding: 2rem;
        border-radius: 20px;
        text-align: center;
        border: 1px solid #e2e8f0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
    }
    .step-card h3 {
        color: #1e293b !important;
    }
    .step-card p {
        color: #64748b !important;
        font-size: 0.9rem;
    }
    .step-number {
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        color: white !important;
        width: 45px;
        height: 45px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 1.2rem;
        margin: 0 auto 1rem auto;
        line-height: 1;
    }
    
    /* ===== DASHBOARD TITLE BOX ===== */
    .dashboard-title-box {
        text-align: center;
        padding: 1.5rem;
        background: white;
        border-radius: 20px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        margin-bottom: 2rem;
    }
    .dashboard-title-box h1 {
        background: linear-gradient(135deg, #6366f1, #8b5cf6, #a855f7);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.2rem;
        margin-bottom: 0.3rem;
    }
    .dashboard-title-box .dt-sub {
        color: #64748b !important;
        font-size: 1rem;
    }
    .dashboard-title-box .dt-info {
        color: #94a3b8 !important;
        font-size: 0.8rem;
    }
    
    /* ===== FOOTER ===== */
    .footer-box {
        text-align: center;
        padding: 2rem;
        color: #94a3b8;
        border-top: 1px solid #e2e8f0;
        margin-top: 3rem;
        background: white;
        border-radius: 20px 20px 0 0;
    }
    .footer-box .ft-main {
        font-size: 1.05rem;
        color: #64748b !important;
    }
    .footer-box .ft-brand {
        color: #6366f1 !important;
        font-weight: 700;
    }
    .footer-box .ft-sub {
        font-size: 0.8rem;
        color: #94a3b8 !important;
    }
    
    /* ===== TEXT AREA ===== */
    .stTextArea textarea {
        background: white !important;
        border: 2px solid #e2e8f0 !important;
        border-radius: 15px !important;
        font-size: 0.95rem !important;
    }
    .stTextArea textarea:focus {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 3px rgba(99,102,241,0.1) !important;
    }
    
    /* ===== BUTTONS ===== */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        border: none !important;
        border-radius: 15px !important;
        font-weight: 600 !important;
        box-shadow: 0 5px 15px rgba(99,102,241,0.3) !important;
        color: white !important;
    }
    .stButton > button:not([kind="primary"]) {
        border-radius: 12px !important;
        border: 2px solid #e2e8f0 !important;
        background: white !important;
        font-weight: 500 !important;
    }
    
    /* ===== DIVIDER ===== */
    hr {
        border-color: #e2e8f0 !important;
    }
    
    /* ===== HEADER BAR ===== */
    header[data-testid="stHeader"] {
        background: rgba(245,247,250,0.95) !important;
        backdrop-filter: blur(10px) !important;
    }
    
    /* ===== FIX: DO NOT TOUCH STREAMLIT INTERNAL COMPONENTS ===== */
    /* This ensures expander arrows, icons, and internal elements work properly */
    [data-testid="stExpander"] summary {
        font-size: 1rem !important;
        line-height: 1.5 !important;
    }
    [data-testid="stExpander"] summary span {
        vertical-align: middle !important;
    }
</style>
""", unsafe_allow_html=True)

# ============== SESSION STATE ==============
if 'prompt_history' not in st.session_state:
    st.session_state.prompt_history = []
if 'dashboard_count' not in st.session_state:
    st.session_state.dashboard_count = 0
if 'data_context' not in st.session_state:
    st.session_state.data_context = ""

# ============== HELPERS ==============
def format_number(value):
    try:
        if isinstance(value, (int, float)):
            if abs(value) >= 10000000: return f"₹{value/10000000:,.2f} Cr"
            elif abs(value) >= 100000: return f"₹{value/100000:,.2f} L"
            elif abs(value) >= 1000: return f"₹{value/1000:,.1f}K"
            elif isinstance(value, float): return f"{value:,.2f}"
            else: return f"{value:,}"
        return str(value)
    except: return str(value)

def create_chart(chart_df, chart_config, color_seq, height):
    ct = chart_config.get('type', 'bar')
    title = chart_config.get('title', 'Chart')
    x = chart_config.get('x', '')
    y = chart_config.get('y', '')
    cc = chart_config.get('color', None)
    af = chart_config.get('aggfunc', 'none')
    tn = chart_config.get('top_n', None)
    so = chart_config.get('sort', 'none')
    
    d = chart_df.copy()
    if cc in ["null", "None", None, "", "none"]: cc = None
    if x not in d.columns: return None
    if ct not in ['histogram'] and y not in d.columns: return None
    
    if af not in ['none', None, ''] and x in d.columns and y in d.columns:
        gc = [x, cc] if cc and cc in d.columns else [x]
        am = {'sum': 'sum', 'mean': 'mean', 'count': 'count'}
        d = d.groupby(gc, as_index=False)[y].agg(am.get(af, 'sum'))
    
    if so == 'desc' and y in d.columns: d = d.sort_values(y, ascending=False)
    elif so == 'asc' and y in d.columns: d = d.sort_values(y, ascending=True)
    if tn and isinstance(tn, int): d = d.head(tn)
    
    cp = cc if cc and cc in d.columns else None
    
    try:
        cf = {
            'bar': lambda: px.bar(d, x=x, y=y, color=cp, title=title, color_discrete_sequence=color_seq, text_auto=True),
            'hbar': lambda: px.bar(d, x=y, y=x, color=cp, title=title, orientation='h', color_discrete_sequence=color_seq, text_auto=True),
            'line': lambda: px.line(d, x=x, y=y, color=cp, title=title, color_discrete_sequence=color_seq, markers=True),
            'pie': lambda: px.pie(d, names=x, values=y, title=title, color_discrete_sequence=color_seq),
            'donut': lambda: px.pie(d, names=x, values=y, title=title, hole=0.45, color_discrete_sequence=color_seq),
            'scatter': lambda: px.scatter(d, x=x, y=y, color=cp, title=title, color_discrete_sequence=color_seq),
            'area': lambda: px.area(d, x=x, y=y, color=cp, title=title, color_discrete_sequence=color_seq),
            'histogram': lambda: px.histogram(d, x=x, title=title, color_discrete_sequence=color_seq, nbins=20),
            'treemap': lambda: px.treemap(d, path=[x], values=y, title=title, color_discrete_sequence=color_seq),
            'funnel': lambda: px.funnel(d, x=y, y=x, title=title, color_discrete_sequence=color_seq),
            'box': lambda: px.box(d, x=x, y=y, title=title, color_discrete_sequence=color_seq),
        }
        fig = cf.get(ct, cf['bar'])()
    except:
        fig = px.bar(d, x=x, y=y, title=title, color_discrete_sequence=color_seq)
    
    fig.update_layout(
        template="plotly_white", paper_bgcolor='rgba(255,255,255,0)',
        plot_bgcolor='rgba(248,250,252,0.5)', height=height,
        font=dict(size=12, family="Inter, sans-serif", color="#334155"),
        title_font=dict(size=16, color="#1e293b"),
        margin=dict(l=20, r=20, t=55, b=20),
        legend=dict(bgcolor='rgba(255,255,255,0.8)', bordercolor='#e2e8f0', borderwidth=1),
        xaxis=dict(gridcolor='#f1f5f9'), yaxis=dict(gridcolor='#f1f5f9')
    )
    return fig

# ============== HEADER ==============
st.markdown('<div class="main-header">AI Dashboard Pro</div>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Upload Excel → Explain Data → Write Prompt → Beautiful Dashboard Ready!</p>', unsafe_allow_html=True)

# ============== SIDEBAR ==============
with st.sidebar:
    st.markdown("## Control Panel")
    st.markdown("---")
    
    api_key = st.text_input("Groq API Key:", type="password")
    if api_key:
        client = Groq(api_key=api_key)
        st.success("AI Connected!")
    else:
        st.warning("API Key Required")
        st.markdown("[Get Free Key](https://console.groq.com/keys)")
    
    st.markdown("---")
    st.markdown("### AI Model")
    model_choice = st.selectbox("Model:", ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "gemma2-9b-it", "mixtral-8x7b-32768"])
    
    st.markdown("---")
    st.markdown("### Chart Theme")
    chart_theme = st.selectbox("Colors:", ["Default Purple", "Ocean Blue", "Forest Green", "Sunset Orange", "Corporate", "Pastel"])
    theme_colors = {
        "Default Purple": ['#6366f1', '#8b5cf6', '#a855f7', '#d946ef', '#ec4899', '#f43f5e'],
        "Ocean Blue": ['#0ea5e9', '#06b6d4', '#14b8a6', '#0891b2', '#0284c7', '#0369a1'],
        "Forest Green": ['#059669', '#10b981', '#34d399', '#6ee7b7', '#047857', '#065f46'],
        "Sunset Orange": ['#f97316', '#fb923c', '#f59e0b', '#eab308', '#ef4444', '#dc2626'],
        "Corporate": ['#1e40af', '#3b82f6', '#60a5fa', '#93c5fd', '#1e3a5f', '#2563eb'],
        "Pastel": ['#c4b5fd', '#a5b4fc', '#99f6e4', '#fde68a', '#fca5a5', '#d8b4fe']
    }
    color_sequence = theme_colors.get(chart_theme, theme_colors["Default Purple"])
    
    st.markdown("---")
    st.markdown("### Layout")
    charts_per_row = st.selectbox("Charts per row:", [1, 2, 3], index=1)
    chart_height = st.slider("Chart Height:", 300, 600, 420, 20)
    
    st.markdown("---")
    st.markdown("### Prompt History")
    if st.session_state.prompt_history:
        for p in reversed(st.session_state.prompt_history[-6:]):
            short = p[:40] + ('...' if len(p) > 40 else '')
            st.markdown(f'<div class="prompt-history">{short}</div>', unsafe_allow_html=True)
        if st.button("Clear History", use_container_width=True):
            st.session_state.prompt_history = []
            st.rerun()
    
    st.markdown("---")
    st.markdown(f"Dashboards: **{st.session_state.dashboard_count}**")

# ============== MAIN ==============
st.markdown("### Step 1: Upload Your Data")
uploaded_file = st.file_uploader("Drag and drop Excel or CSV file", type=["xlsx", "xls", "csv"])

if uploaded_file is not None:
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
            sheet_name = "CSV"
        else:
            xls = pd.ExcelFile(uploaded_file)
            sns_list = xls.sheet_names
            sheet_name = st.selectbox("Select Sheet:", sns_list) if len(sns_list) > 1 else sns_list[0]
            df = pd.read_excel(uploaded_file, sheet_name=sheet_name)
        
        df.columns = df.columns.str.strip()
        text_columns = df.select_dtypes(include='object').columns.tolist()
        num_columns = df.select_dtypes(include='number').columns.tolist()
        
        # STATS BAR
        st.markdown(f"""
        <div class="stats-bar">
            <div class="stats-item">
                <div class="stats-number">{uploaded_file.name}</div>
                <div class="stats-label">File</div>
            </div>
            <div class="stats-item">
                <div class="stats-number">{df.shape[0]:,}</div>
                <div class="stats-label">Rows</div>
            </div>
            <div class="stats-item">
                <div class="stats-number">{df.shape[1]}</div>
                <div class="stats-label">Columns</div>
            </div>
            <div class="stats-item">
                <div class="stats-number">{len(num_columns)}</div>
                <div class="stats-label">Numbers</div>
            </div>
            <div class="stats-item">
                <div class="stats-number">{len(text_columns)}</div>
                <div class="stats-label">Text</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # ============== DATA CONTEXT ==============
        st.markdown("---")
        st.markdown("### Step 2: Explain Your Data")
        
        st.markdown("""
        <div class="context-box">
            <h4>Tell AI What Your Columns Mean</h4>
            <p class="context-desc">
                Write below what each column represents in your data. 
                The more you explain, the better the dashboard will be!
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Show columns
        st.markdown("**Your Data Columns:**")
        chip_parts = []
        for col in df.columns:
            dtype = str(df[col].dtype)
            nunique = df[col].nunique()
            samples = str(df[col].dropna().head(2).tolist())
            if 'int' in dtype or 'float' in dtype:
                chip_parts.append(f'<span class="column-chip chip-num">NUM: {col} ({nunique} unique, eg: {samples})</span>')
            else:
                chip_parts.append(f'<span class="column-chip chip-text">TXT: {col} ({nunique} unique, eg: {samples})</span>')
        
        st.markdown(" ".join(chip_parts), unsafe_allow_html=True)
        
        st.markdown("")
        data_context = st.text_area(
            "Describe your data (Hindi or English):",
            value=st.session_state.data_context,
            placeholder="Examples:\n- cust = customer code\n- amt = sales amount in rupees\n- prod = product name\n- qty = quantity\n- ye monthly sales data hai",
            height=130,
            help="Batao har column ka matlab kya hai"
        )
        if data_context:
            st.session_state.data_context = data_context
        
        with st.expander("Need Help? Click here for examples"):
            st.markdown("""
**Example 1 - Sales Data:**  
cust = customer code, amt = sales amount, prod = product name, qty = quantity, reg = region

**Example 2 - Employee Data:**  
emp_id = employee id, sal = salary, dept = department, doj = date of joining

**Example 3 - Inventory:**  
sku = product code, wh = warehouse, stk = stock quantity, mrp = price
            """)
        
        # ============== FILTERS ==============
        st.markdown("---")
        st.markdown("### Filters")
        
        if text_columns:
            nf = min(len(text_columns), 5)
            fcols = st.columns(nf)
            fdf = df.copy()
            af_count = 0
            for i in range(nf):
                col = text_columns[i]
                with fcols[i]:
                    uv = ["All"] + sorted(df[col].dropna().unique().tolist())
                    sel = st.selectbox(f"{col}", uv, key=f"f_{col}")
                    if sel != "All":
                        fdf = fdf[fdf[col] == sel]
                        af_count += 1
            if af_count > 0:
                st.info(f"{af_count} filter(s) active - Showing {len(fdf):,} of {len(df):,} rows")
                df = fdf
        
        # DATA PREVIEW
        with st.expander("Data Preview"):
            tab1, tab2 = st.tabs(["Data Table", "Statistics"])
            with tab1:
                st.dataframe(df.head(50), use_container_width=True, height=400)
            with tab2:
                st.dataframe(df.describe().round(2), use_container_width=True)
            st.download_button("Download Data CSV", data=df.to_csv(index=False).encode('utf-8'), file_name="data.csv", mime="text/csv")
        
        st.markdown("---")
        
        # ============== AUTO DASHBOARD ==============
        st.markdown("### Quick Auto Dashboard (No AI)")
        
        if st.button("Generate Auto Dashboard", use_container_width=True, type="primary"):
            st.markdown("---")
            st.markdown(f"""
            <div class="dashboard-title-box">
                <h1>Auto Dashboard</h1>
                <p class="dt-sub">{uploaded_file.name}</p>
                <p class="dt-info">{datetime.now().strftime('%I:%M %p')} | {len(df):,} rows analyzed</p>
            </div>
            """, unsafe_allow_html=True)
            
            if num_columns:
                amc = st.columns(min(len(num_columns), 5))
                acl = ["metric-purple", "metric-emerald", "metric-amber", "metric-rose", "metric-cyan"]
                for i, c in enumerate(num_columns[:5]):
                    with amc[i]:
                        st.markdown(f"""
                        <div class="{acl[i%5]}">
                            <div class="metric-icon">{"💰📈📦🎯⭐"[i%5]}</div>
                            <div class="metric-label">TOTAL {c.upper()}</div>
                            <div class="metric-value">{format_number(df[c].sum())}</div>
                        </div>
                        """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            if text_columns and num_columns:
                ac = st.columns(charts_per_row)
                with ac[0]:
                    st.markdown('<div class="chart-box">', unsafe_allow_html=True)
                    adf = df.groupby(text_columns[0], as_index=False)[num_columns[0]].sum().sort_values(num_columns[0], ascending=False).head(10)
                    fig = px.bar(adf, x=text_columns[0], y=num_columns[0], title=f"{num_columns[0]} by {text_columns[0]}", color_discrete_sequence=color_sequence, text_auto=True)
                    fig.update_layout(template="plotly_white", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(248,250,252,0.5)', height=chart_height, font=dict(color="#334155"), title_font=dict(color="#1e293b"))
                    st.plotly_chart(fig, use_container_width=True)
                    st.markdown('</div>', unsafe_allow_html=True)
                
                if charts_per_row >= 2:
                    with ac[1]:
                        st.markdown('<div class="chart-box">', unsafe_allow_html=True)
                        adf2 = df.groupby(text_columns[0], as_index=False)[num_columns[0]].sum()
                        fig2 = px.pie(adf2, names=text_columns[0], values=num_columns[0], title=f"{num_columns[0]} Distribution", hole=0.45, color_discrete_sequence=color_sequence)
                        fig2.update_layout(template="plotly_white", paper_bgcolor='rgba(0,0,0,0)', height=chart_height, font=dict(color="#334155"), title_font=dict(color="#1e293b"))
                        st.plotly_chart(fig2, use_container_width=True)
                        st.markdown('</div>', unsafe_allow_html=True)
                
                if charts_per_row >= 3 and len(num_columns) > 1:
                    with ac[2]:
                        st.markdown('<div class="chart-box">', unsafe_allow_html=True)
                        fs = px.scatter(df, x=num_columns[0], y=num_columns[1], title=f"{num_columns[0]} vs {num_columns[1]}", color_discrete_sequence=color_sequence)
                        fs.update_layout(template="plotly_white", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(248,250,252,0.5)', height=chart_height, font=dict(color="#334155"), title_font=dict(color="#1e293b"))
                        st.plotly_chart(fs, use_container_width=True)
                        st.markdown('</div>', unsafe_allow_html=True)
                
                # Row 2
                ac2 = st.columns(charts_per_row)
                ci = 0
                if len(text_columns) > 1:
                    with ac2[ci]:
                        st.markdown('<div class="chart-box">', unsafe_allow_html=True)
                        adf3 = df.groupby(text_columns[1], as_index=False)[num_columns[0]].sum().sort_values(num_columns[0], ascending=False)
                        fig3 = px.bar(adf3, x=num_columns[0], y=text_columns[1], title=f"{num_columns[0]} by {text_columns[1]}", orientation='h', color_discrete_sequence=[color_sequence[2]], text_auto=True)
                        fig3.update_layout(template="plotly_white", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(248,250,252,0.5)', height=chart_height, font=dict(color="#334155"), title_font=dict(color="#1e293b"))
                        st.plotly_chart(fig3, use_container_width=True)
                        st.markdown('</div>', unsafe_allow_html=True)
                    ci += 1
                
                if len(num_columns) > 0 and ci < charts_per_row:
                    with ac2[ci]:
                        st.markdown('<div class="chart-box">', unsafe_allow_html=True)
                        fig4 = px.histogram(df, x=num_columns[0], title=f"{num_columns[0]} Distribution", color_discrete_sequence=[color_sequence[4 % len(color_sequence)]], nbins=20)
                        fig4.update_layout(template="plotly_white", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(248,250,252,0.5)', height=chart_height, font=dict(color="#334155"), title_font=dict(color="#1e293b"))
                        st.plotly_chart(fig4, use_container_width=True)
                        st.markdown('</div>', unsafe_allow_html=True)
                
                # Summary
                st.markdown("#### Data Summary")
                st.markdown('<div class="summary-section">', unsafe_allow_html=True)
                vnums = [c for c in num_columns if c in df.columns][:4]
                if vnums:
                    summary = df.groupby(text_columns[0], as_index=False)[vnums].sum().sort_values(vnums[0], ascending=False)
                    summary.insert(0, 'Rank', range(1, len(summary) + 1))
                    st.dataframe(summary, use_container_width=True, hide_index=True)
                st.markdown('</div>', unsafe_allow_html=True)
            
            st.success("Auto Dashboard Complete!")
        
        st.markdown("---")
        
        # ============== AI DASHBOARD ==============
        st.markdown("### Step 3: AI Smart Dashboard")
        st.caption("Write in Hindi or English - AI will understand!")
        
        # Quick Prompts
        qpc = st.columns(6)
        qps = ["Full Dashboard", "Sales Analysis", "Top Performers", "Show Trends", "Compare Data", "Give Insights"]
        sq = None
        for i, q in enumerate(qps):
            with qpc[i]:
                if st.button(q, key=f"qp_{i}", use_container_width=True):
                    sq = q
        
        user_prompt = st.text_area(
            "Write your prompt (Hindi or English):",
            value=sq if sq else "",
            placeholder="Examples:\n- cust me customer code hai, kitne unique customers hai?\n- amt me sales hai, product wise chart banao\n- monthly trend dikhao\n- top 10 by sales",
            height=100
        )
        
        cb1, cb2 = st.columns([4, 1])
        with cb1:
            gen_btn = st.button("Generate AI Dashboard!", use_container_width=True, type="primary")
        with cb2:
            if st.button("Clear", use_container_width=True):
                st.rerun()
        
        # ============== AI GENERATION ==============
        if gen_btn and user_prompt and api_key:
            with st.spinner("AI is designing your dashboard... please wait 10-15 seconds..."):
                
                st.session_state.prompt_history.append(user_prompt)
                st.session_state.dashboard_count += 1
                
                # Build detailed column info
                columns_detail = []
                for col in df.columns:
                    dtype = str(df[col].dtype)
                    nunique = df[col].nunique()
                    samples = df[col].dropna().head(5).tolist()
                    info = f"- Column: '{col}' | Type: {dtype} | Unique: {nunique} | Samples: {samples}"
                    if 'int' in dtype or 'float' in dtype:
                        info += f" | Min: {df[col].min()} | Max: {df[col].max()} | Sum: {df[col].sum()} | Avg: {df[col].mean():.2f}"
                    else:
                        top_vals = df[col].value_counts().head(5).to_dict()
                        info += f" | Top values: {top_vals}"
                    columns_detail.append(info)
                
                columns_text = "\n".join(columns_detail)
                
                context_text = ""
                if data_context:
                    context_text = f"""

USER'S DATA DESCRIPTION (VERY IMPORTANT):
{data_context}

Use this to understand what each column actually represents.
Example: if user says "cust = customer code" then 'cust' column has customer codes.
"""
                
                ai_prompt = f"""
You are an expert data analyst who understands Hindi, English, and Hinglish.

DATA:
Rows: {df.shape[0]} | Columns: {df.shape[1]}

COLUMNS:
{columns_text}
{context_text}

USER REQUEST: "{user_prompt}"

UNDERSTAND HINDI:
- "kitne hai" / "kitne unique" = count unique values
- "total batao" = sum
- "sabse zyada" = max / top values  
- "sabse kam" = min / bottom values
- "trend dikhao" = line chart
- "compare karo" = grouped bar chart
- "X me Y hai" = column X contains Y type data
- "dikhao" = show/display
- "banao" = create/make

Return ONLY valid JSON:
{{
    "title": "Dashboard Title",
    "subtitle": "Description",
    "metrics": [
        {{
            "label": "Descriptive Label",
            "column": "exact_column_name",
            "operation": "sum/mean/count/max/min/nunique",
            "color": "purple/emerald/amber/rose/cyan",
            "icon": "emoji"
        }}
    ],
    "charts": [
        {{
            "type": "bar/line/pie/scatter/area/histogram/donut/hbar/treemap/funnel/box",
            "title": "Chart Title",
            "x": "column_name",
            "y": "column_name",
            "color": "null",
            "aggfunc": "sum/mean/count/none",
            "top_n": null,
            "sort": "desc/asc/none"
        }}
    ],
    "insights": ["insight1", "insight2", "insight3"],
    "summary_table": {{
        "group_by": "column",
        "values": ["col1", "col2"],
        "aggfunc": "sum"
    }}
}}

RULES:
1. Use EXACT column names (like 'cust' not 'customer')
2. Use DESCRIPTIVE labels/titles (like 'Total Customers' not 'cust')
3. 3-5 metrics, 4-8 charts, 3-4 insights
4. For nunique: count distinct values
5. ONLY JSON output, no extra text
6. color = "null" if not needed
"""
                
                try:
                    response = client.chat.completions.create(
                        model=model_choice,
                        messages=[
                            {
                                "role": "system",
                                "content": "You understand Hindi, English, Hinglish. 'kitne hai'=count unique. 'total'=sum. 'dikhao'=show. 'banao'=create. 'X me Y hai'=column X contains Y. Output ONLY valid JSON."
                            },
                            {"role": "user", "content": ai_prompt}
                        ],
                        temperature=0.1,
                        max_tokens=4000
                    )
                    
                    rt = response.choices[0].message.content.strip()
                    rt = rt.replace("```json", "").replace("```", "").strip()
                    js = rt.find('{')
                    je = rt.rfind('}') + 1
                    if js != -1 and je > js: rt = rt[js:je]
                    
                    dashboard = json.loads(rt)
                    
                    # ============== RENDER ==============
                    st.markdown("---")
                    title = dashboard.get('title', 'AI Dashboard')
                    subtitle = dashboard.get('subtitle', '')
                    
                    st.markdown(f"""
                    <div class="dashboard-title-box">
                        <h1>{title}</h1>
                        <p class="dt-sub">{subtitle}</p>
                        <p class="dt-info">{datetime.now().strftime('%I:%M %p')} | Prompt: "{user_prompt[:60]}"</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # METRICS
                    metrics = dashboard.get('metrics', [])
                    cmap = {"purple":"metric-purple","emerald":"metric-emerald","green":"metric-emerald","amber":"metric-amber","orange":"metric-amber","rose":"metric-rose","red":"metric-rose","cyan":"metric-cyan","blue":"metric-cyan"}
                    dcls = ["metric-purple","metric-emerald","metric-amber","metric-rose","metric-cyan"]
                    
                    if metrics:
                        mc = st.columns(len(metrics))
                        for i, m in enumerate(metrics):
                            with mc[i]:
                                cn = m.get('column', '')
                                op = m.get('operation', 'sum')
                                lb = m.get('label', cn)
                                cl = m.get('color', 'purple')
                                ic = m.get('icon', '📊')
                                cc_class = cmap.get(cl, dcls[i%5])
                                
                                try:
                                    if cn in df.columns:
                                        if op == 'nunique': value = df[cn].nunique()
                                        elif op == 'sum': value = df[cn].sum()
                                        elif op == 'mean': value = df[cn].mean()
                                        elif op == 'count': value = df[cn].count()
                                        elif op == 'max': value = df[cn].max()
                                        elif op == 'min': value = df[cn].min()
                                        else: value = df[cn].sum()
                                        fv = format_number(value)
                                    else: fv = "N/A"
                                except: fv = "N/A"
                                
                                st.markdown(f"""
                                <div class="{cc_class}">
                                    <div class="metric-icon">{ic}</div>
                                    <div class="metric-label">{lb.upper()}</div>
                                    <div class="metric-value">{fv}</div>
                                </div>
                                """, unsafe_allow_html=True)
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    
                    # CHARTS
                    charts = dashboard.get('charts', [])
                    for idx in range(0, len(charts), charts_per_row):
                        ccols = st.columns(charts_per_row)
                        for j in range(charts_per_row):
                            if idx+j < len(charts):
                                with ccols[j]:
                                    st.markdown('<div class="chart-box">', unsafe_allow_html=True)
                                    try:
                                        fig = create_chart(df, charts[idx+j], color_sequence, chart_height)
                                        if fig: st.plotly_chart(fig, use_container_width=True)
                                        else: st.warning("Column not found - skipped")
                                    except Exception as e:
                                        st.error(f"Chart error: {str(e)}")
                                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    # SUMMARY TABLE
                    stc = dashboard.get('summary_table', None)
                    if stc:
                        st.markdown("---")
                        st.markdown("#### Summary Table")
                        st.markdown('<div class="summary-section">', unsafe_allow_html=True)
                        try:
                            gc = stc.get('group_by', '')
                            vc = [v for v in stc.get('values', []) if v in df.columns]
                            ag = stc.get('aggfunc', 'sum')
                            if gc in df.columns and vc:
                                sdf = df.groupby(gc, as_index=False)[vc].agg(ag).sort_values(vc[0], ascending=False)
                                sdf.insert(0, 'Rank', range(1, len(sdf)+1))
                                st.dataframe(sdf, use_container_width=True, hide_index=True)
                        except Exception as e:
                            st.warning(f"Summary error: {str(e)}")
                        st.markdown('</div>', unsafe_allow_html=True)
                    
                    # INSIGHTS
                    insights = dashboard.get('insights', [])
                    if insights:
                        st.markdown("---")
                        st.markdown("#### AI Business Insights")
                        ic2 = st.columns(2)
                        for i, ins in enumerate(insights):
                            with ic2[i%2]:
                                st.markdown(f'<div class="insight-box"><p class="insight-text">{ins}</p></div>', unsafe_allow_html=True)
                    
                    # DOWNLOAD
                    st.markdown("---")
                    st.markdown("#### Export Dashboard")
                    dlc = st.columns(4)
                    with dlc[0]:
                        rpt = f"{'='*50}\n{title}\n{subtitle}\n{datetime.now().strftime('%d %B %Y %I:%M %p')}\n{'='*50}\n\nPrompt: {user_prompt}\nContext: {data_context}\nRows: {df.shape[0]:,}\n\nMetrics:\n"
                        for m in metrics: rpt += f"  - {m.get('label','')}\n"
                        rpt += "\nCharts:\n"
                        for c in charts: rpt += f"  - {c.get('title','')} [{c.get('type','')}]\n"
                        rpt += "\nInsights:\n"
                        for ins in insights: rpt += f"  - {ins}\n"
                        st.download_button("Report TXT", data=rpt, file_name=f"report_{datetime.now().strftime('%Y%m%d')}.txt", use_container_width=True)
                    with dlc[1]:
                        st.download_button("Data CSV", data=df.to_csv(index=False).encode('utf-8'), file_name="data.csv", mime="text/csv", use_container_width=True)
                    with dlc[2]:
                        st.download_button("Config JSON", data=json.dumps(dashboard, indent=2, ensure_ascii=False), file_name="config.json", mime="application/json", use_container_width=True)
                    with dlc[3]:
                        try:
                            buf = io.BytesIO()
                            df.to_excel(buf, index=False, engine='openpyxl')
                            st.download_button("Data Excel", data=buf.getvalue(), file_name="data.xlsx", use_container_width=True)
                        except: pass
                    
                    st.success("AI Dashboard Complete!")
                    st.balloons()
                    
                except json.JSONDecodeError:
                    st.error("Parse error - Please try again!")
                    with st.expander("Debug Info"):
                        st.code(rt)
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        
        elif gen_btn and not api_key:
            st.warning("Please add API Key in sidebar!")
        elif gen_btn and not user_prompt:
            st.warning("Please write a prompt!")

    except Exception as e:
        st.error(f"File error: {str(e)}")

else:
    # WELCOME
    st.markdown("""
    <div class="upload-box">
        <div style="font-size: 4rem; margin-bottom: 1rem;">📁</div>
        <h2>Upload Your Excel or CSV File</h2>
        <p style="color: #64748b; font-size: 1.1rem;">Drag and drop or click Browse to get started</p>
        <p style="color: #8b5cf6; margin-top: 1rem;">Now with Hindi Understanding!</p>
        <p style="color: #94a3b8; font-size: 0.85rem;">Write "cust me customer hai" and AI will understand perfectly!</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("")
    st.markdown("")
    
    st.markdown("### Features")
    fc = st.columns(5)
    features = [
        ("🧠", "Hindi Smart AI", "Write in Hindi - AI understands context perfectly"),
        ("📊", "13+ Charts", "Bar, Pie, Line, Donut, Treemap, Scatter and more"),
        ("✏️", "Data Context", "Explain your data for perfect dashboards"),
        ("🎨", "6 Themes", "Purple, Ocean, Forest, Sunset, Corporate, Pastel"),
        ("📥", "Export All", "Download Report, CSV, JSON, Excel")
    ]
    for i, (icon, title, desc) in enumerate(features):
        with fc[i]:
            st.markdown(f"""
            <div class="feature-card">
                <div style="font-size: 2.5rem; margin-bottom: 0.8rem;">{icon}</div>
                <h3>{title}</h3>
                <p>{desc}</p>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("")
    st.markdown("### How It Works")
    sc = st.columns(4)
    steps = [
        ("1", "Upload", "Upload Excel or CSV file"),
        ("2", "Explain", "Tell AI what columns mean"),
        ("3", "Prompt", "Write what dashboard you want"),
        ("4", "Dashboard", "AI creates it instantly!")
    ]
    for i, (n, t, d) in enumerate(steps):
        with sc[i]:
            st.markdown(f"""
            <div class="step-card">
                <div class="step-number">{n}</div>
                <h3>{t}</h3>
                <p>{d}</p>
            </div>
            """, unsafe_allow_html=True)

# FOOTER
st.markdown(f"""
<div class="footer-box">
    <p class="ft-main">Made with love | <span class="ft-brand">AI Dashboard Pro</span> v7.0</p>
    <p class="ft-sub">Powered by Groq AI | Hindi + English | 100% FREE</p>
</div>
""", unsafe_allow_html=True)