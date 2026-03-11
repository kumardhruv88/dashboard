import streamlit as st
import pandas as pd
from utils.data_loader import load_and_merge_data

# Page config
st.set_page_config(
    page_title="RetailPulse",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS
def load_css():
    with open('assets/style.css', 'r') as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

load_css()

# Data Loading (Cached)
@st.cache_data(ttl=3599) # Invalidated cache to pick up payment_type
def get_data():
    return load_and_merge_data()

with st.spinner("Loading 100k+ records from Olist Dataset..."):
    df_master = get_data()

# Global State & Filters
st.sidebar.markdown("""
<div style="text-align: center; margin-bottom: 2rem; padding-top: 1rem;">
    <h2 style="background: linear-gradient(135deg, #38BDF8 0%, #3B82F6 100%); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0; font-weight: 800; font-size: 1.8rem;">RetailPulse</h2>
    <p style="color: #64748B; font-size: 0.85rem; letter-spacing: 0.1em; text-transform: uppercase; font-weight: 600; margin-top: -5px;">Intelligence Hub 🚀</p>
    <hr style="border-color: rgba(255,255,255,0.05); margin-top: 1.5rem;">
</div>
""", unsafe_allow_html=True)

# Date Range Filter
min_date = df_master['order_purchase_timestamp'].min()
max_date = df_master['order_purchase_timestamp'].max()

st.sidebar.markdown("<div style='margin-bottom: -1rem; color: #E2E8F0; font-weight: 600; font-size: 0.95rem;'>📅 Time Period</div>", unsafe_allow_html=True)
date_range = st.sidebar.date_input(
    " ",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Category Filter
all_categories = df_master['product_category_name_english'].dropna().unique().tolist()
st.sidebar.markdown("<div style='margin-top: 1rem; margin-bottom: -1rem; color: #E2E8F0; font-weight: 600; font-size: 0.95rem;'>🏷️ Departments</div>", unsafe_allow_html=True)
selected_categories = st.sidebar.multiselect(
    " ",
    options=all_categories,
    default=[] # Empty means all
)

# Apply Global Filters
if len(date_range) == 2:
    start_date, end_date = date_range
    mask = (df_master['order_purchase_timestamp'].dt.date >= start_date) & \
           (df_master['order_purchase_timestamp'].dt.date <= end_date)
    df_filtered = df_master.loc[mask]
else:
    df_filtered = df_master

if selected_categories:
    df_filtered = df_filtered[df_filtered['product_category_name_english'].isin(selected_categories)]

# Save filtered df to session state so pages can use it
st.session_state['df_filtered'] = df_filtered
st.session_state['df_master'] = df_master
st.session_state['global_filters'] = {
    'date_range': [str(d) for d in date_range],
    'categories': selected_categories if selected_categories else "All"
}

st.sidebar.markdown("<hr style='border-color: rgba(255,255,255,0.05);'>", unsafe_allow_html=True)
st.sidebar.info("💡 Select a module above to dive into the data.")

# Set up some dynamic stats for the homepage
total_orders = f"{df_master['order_id'].nunique():,}"
total_rev = f"₹{df_master['revenue'].sum() / 1000000:.1f}M"
active_customers = f"{df_master['customer_id'].nunique():,}"

st.markdown(f"""
<style>
@keyframes float {{
0% {{ transform: translateY(0px); }}
50% {{ transform: translateY(-10px); }}
100% {{ transform: translateY(0px); }}
}}
.stat-badge {{
display: inline-block;
background: rgba(56, 189, 248, 0.1);
border: 1px solid rgba(56, 189, 248, 0.3);
color: #38BDF8;
padding: 8px 16px;
border-radius: 9999px;
font-size: 0.9rem;
font-weight: 600;
margin: 0 10px;
animation: float 4s ease-in-out infinite;
}}
.stat-badge:nth-child(2) {{ animation-delay: 0.5s; }}
.stat-badge:nth-child(3) {{ animation-delay: 1s; }}
</style>

<div style="text-align: center; padding: 5rem 0 3rem 0; position: relative;">
<div style="position: absolute; top: -50px; left: 50%; transform: translateX(-50%); width: 600px; height: 600px; background: radial-gradient(circle, rgba(56,189,248,0.1) 0%, rgba(0,0,0,0) 70%); z-index: -1; pointer-events: none;"></div>

<div style="margin-bottom: 2rem;">
<span class="stat-badge">📦 {total_orders} Orders</span>
<span class="stat-badge">💰 {total_rev} Vol.</span>
<span class="stat-badge">👥 {active_customers} Users</span>
</div>

<h1 style="font-size: 4.5rem; font-weight: 800; line-height: 1.1; margin-bottom: 1.5rem; letter-spacing: -0.03em;">
Data into <br>
<span style="background: linear-gradient(135deg, #38BDF8 0%, #A855F7 100%); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;">Decisions.</span>
</h1>

<p style="color: #94A3B8; font-size: 1.25rem; max-width: 650px; margin: 0 auto 3rem auto; line-height: 1.6;">
Stop guessing. Start knowing. RetailPulse connects your entire commerce ecosystem, 
surfacing hidden trends and precise actions mapped directly from real transaction data.
</p>
</div>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div style="background: rgba(30, 41, 59, 0.4); padding: 32px 24px; border-radius: 20px; border: 1px solid rgba(255,255,255,0.05); text-align: left; height: 100%; transition: transform 0.3s ease; cursor: default;" onmouseover="this.style.transform='translateY(-5px)'; this.style.borderColor='rgba(56,189,248,0.3)';" onmouseout="this.style.transform='translateY(0)'; this.style.borderColor='rgba(255,255,255,0.05)';">
        <div style="background: rgba(56, 189, 248, 0.1); width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; margin-bottom: 1rem; border: 1px solid rgba(56, 189, 248, 0.2);">📊</div>
        <h3 style="margin-top:0; color:#F8FAFC; font-size: 1.2rem; margin-bottom: 0.5rem;">Macro Executive View</h3>
        <p style="color:#94A3B8; font-size:0.95rem; line-height: 1.5;">Monitor pulse KPIs. Instantly see how revenue and order velocity are trending across product lines.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div style="background: rgba(30, 41, 59, 0.4); padding: 32px 24px; border-radius: 20px; border: 1px solid rgba(255,255,255,0.05); text-align: left; height: 100%; transition: transform 0.3s ease; cursor: default;" onmouseover="this.style.transform='translateY(-5px)'; this.style.borderColor='rgba(168,85,247,0.3)';" onmouseout="this.style.transform='translateY(0)'; this.style.borderColor='rgba(255,255,255,0.05)';">
        <div style="background: rgba(168, 85, 247, 0.1); width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; margin-bottom: 1rem; border: 1px solid rgba(168, 85, 247, 0.2);">🎯</div>
        <h3 style="margin-top:0; color:#F8FAFC; font-size: 1.2rem; margin-bottom: 0.5rem;">Frictionless Funnels</h3>
        <p style="color:#94A3B8; font-size:0.95rem; line-height: 1.5;">Identify exactly where users abandon carts and visualize cohort retention over time.</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div style="background: rgba(30, 41, 59, 0.4); padding: 32px 24px; border-radius: 20px; border: 1px solid rgba(255,255,255,0.05); text-align: left; height: 100%; transition: transform 0.3s ease; cursor: default;" onmouseover="this.style.transform='translateY(-5px)'; this.style.borderColor='rgba(52,211,153,0.3)';" onmouseout="this.style.transform='translateY(0)'; this.style.borderColor='rgba(255,255,255,0.05)';">
        <div style="background: rgba(52, 211, 153, 0.1); width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; margin-bottom: 1rem; border: 1px solid rgba(52, 211, 153, 0.2);">🧠</div>
        <h3 style="margin-top:0; color:#F8FAFC; font-size: 1.2rem; margin-bottom: 0.5rem;">Gemini AI Integrated</h3>
        <p style="color:#94A3B8; font-size:0.95rem; line-height: 1.5;">Chat with your dashboard. Ask natural language questions and get deep, structured analysis instantly.</p>
    </div>
    """, unsafe_allow_html=True)

