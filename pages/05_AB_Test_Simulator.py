import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from scipy.stats import norm
from statsmodels.stats.proportion import proportions_ztest
from statsmodels.stats.power import NormalIndPower
from utils.gemini_chat import render_gemini_chat

st.title("A/B Test Simulator")
st.markdown("Simulate controlled experiments and determine statistical significance.")

if 'df_filtered' not in st.session_state:
    st.warning("Please access this page through the main app.py file.")
    st.stop()

df = st.session_state['df_filtered']
filters = st.session_state.get('global_filters', {})

# Real Data Toggle
use_real = st.toggle("Use Real Dataset (Compare Credit Card vs Boleto AOV)", value=False)

# Defaults
conv_a, conv_b, vis_a, vis_b = 250, 310, 5000, 5000

if use_real and not df.empty and 'payment_type' in df.columns:
    st.info("Using real data. We simulate 'conversions' as Orders > ₹150 for Credit Card vs Boleto.")
    # Credit Card
    df_cc = df[df['payment_type'] == 'credit_card']
    card_orders = df_cc.groupby('order_id')['payment_value'].sum()
    vis_a = len(card_orders)
    conv_a = (card_orders > 150).sum()
    
    # Boleto
    df_bol = df[df['payment_type'] == 'boleto']
    bol_orders = df_bol.groupby('order_id')['payment_value'].sum()
    vis_b = len(bol_orders)
    conv_b = (bol_orders > 150).sum()
    
    # Scale down if too large for generic vis limits but stats work fine
    st.markdown(f"**Real Data Loaded**: CC Visitors={vis_a}, CC Conv={conv_a} | Boleto Visitors={vis_b}, Boleto Conv={conv_b}")

# Layout Inputs
col1, col2 = st.columns(2)

with col1:
    st.subheader("Group A (Control)")
    a_vis = st.number_input("Group A Visitors", min_value=1, value=int(vis_a))
    a_conv = st.number_input("Group A Conversions", min_value=0, max_value=int(a_vis), value=int(conv_a))

with col2:
    st.subheader("Group B (Variant)")
    b_vis = st.number_input("Group B Visitors", min_value=1, value=int(vis_b))
    b_conv = st.number_input("Group B Conversions", min_value=0, max_value=int(b_vis), value=int(conv_b))

conf_level_str = st.selectbox("Confidence Level", ["90%", "95%", "99%"], index=1)
alpha_map = {"90%": 0.10, "95%": 0.05, "99%": 0.01}
alpha = alpha_map[conf_level_str]

if st.button("Run Test", type="primary"):
    
    # Rates
    rate_a = a_conv / a_vis
    rate_b = b_conv / b_vis
    uplift = (rate_b - rate_a) / rate_a if rate_a > 0 else 0
    
    # Z-Test
    counts = np.array([b_conv, a_conv])
    nobs = np.array([b_vis, a_vis])
    z_stat, p_val = proportions_ztest(counts, nobs, alternative='larger' if rate_b > rate_a else 'two-sided')
    
    # Determine significance
    is_significant = p_val < alpha
    
    # Power Calculation (Post-hoc)
    # effect size h = 2*arcsin(sqrt(p1)) - 2*arcsin(sqrt(p2))
    import statsmodels.stats.proportion as smp
    effect_size = smp.proportion_effectsize(rate_b, rate_a)
    power_analysis = NormalIndPower()
    power = power_analysis.solve_power(effect_size=effect_size, nobs1=b_vis, alpha=alpha, ratio=a_vis/b_vis, alternative='larger' if rate_b > rate_a else 'two-sided')

    st.markdown("---")
    if is_significant and rate_b > rate_a:
        st.success(f"🎉 **B wins — ship it!** (The variant is statistically better with {conf_level_str} confidence)")
    elif is_significant and rate_b < rate_a:
        st.error(f"📉 **A wins — discard variant.** (The control is significantly better)")
    else:
        st.warning("⚖️ **No clear winner — keep testing.** (Difference is not statistically significant)")
        
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Conv. Rate A", f"{rate_a:.2%}")
    c2.metric("Conv. Rate B", f"{rate_b:.2%}", delta=f"{uplift:+.2%}")
    c3.metric("P-Value", f"{p_val:.4f}", "- significant" if is_significant else "+ not significant")
    c4.metric("Statistical Power", f"{power:.1%}")

    # -------------------------------------------------------------------------
    # Visualisation A — Conversion Rate Comparison
    # -------------------------------------------------------------------------
    st.subheader("Conversion Rates & 95% Confidence Intervals")
    
    # Standard Errors
    se_a = np.sqrt(rate_a * (1 - rate_a) / a_vis)
    se_b = np.sqrt(rate_b * (1 - rate_b) / b_vis)
    
    # Z-score for CI
    z_ci = norm.ppf(1 - alpha/2)
    ci_a = z_ci * se_a
    ci_b = z_ci * se_b
    
    fig_ci = go.Figure()
    fig_ci.add_trace(go.Bar(
        x=[rate_a, rate_b],
        y=['Group A', 'Group B'],
        orientation='h',
        error_x=dict(type='data', array=[ci_a, ci_b], visible=True),
        marker_color=['#1f77b4', '#2ca02c']
    ))
    fig_ci.update_layout(template='plotly_dark', paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", xaxis_tickformat='.1%')
    st.plotly_chart(fig_ci, use_container_width=True)

    # -------------------------------------------------------------------------
    # Visualisation B — Distribution Overlap Chart
    # -------------------------------------------------------------------------
    st.subheader("Probability Distributions")
    st.markdown("Visualizing the normal approximation of the conversion distributions.")
    
    x = np.linspace(min(rate_a - 4*se_a, rate_b - 4*se_b), max(rate_a + 4*se_a, rate_b + 4*se_b), 1000)
    y_a = norm.pdf(x, rate_a, se_a)
    y_b = norm.pdf(x, rate_b, se_b)

    fig_dist = go.Figure()
    fig_dist.add_trace(go.Scatter(x=x, y=y_a, fill='tozeroy', name='Group A', mode='none', fillcolor='rgba(31, 119, 180, 0.5)'))
    fig_dist.add_trace(go.Scatter(x=x, y=y_b, fill='tozeroy', name='Group B', mode='none', fillcolor='rgba(44, 160, 44, 0.5)'))
    
    fig_dist.update_layout(template='plotly_dark', paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", xaxis_tickformat='.1%')
    st.plotly_chart(fig_dist, use_container_width=True)


# -------------------------------------------------------------------------
# Visualisation C — Sample Size Calculator
# -------------------------------------------------------------------------
st.markdown("---")
with st.expander("Sample Size Calculator (Pre-Test Planning)"):
    st.markdown("Determine how many users you need to detect a meaningful effect.")
    cleft, cright = st.columns(2)
    with cleft:
        base_rate = st.number_input("Baseline Conversion Rate (%)", min_value=0.1, value=5.0) / 100.0
        mde = st.number_input("Minimum Detectable Effect (Relative %)", min_value=1.0, value=10.0) / 100.0
    with cright:
        power_target = st.slider("Target Power (%)", min_value=50, max_value=99, value=80) / 100.0
        alpha_target = st.selectbox("Significance Level (Alpha)", [0.01, 0.05, 0.10], index=1)
        
    calc_button = st.button("Calculate Minimum Sample Size")
    if calc_button:
        # Calculate new rate
        new_rate = base_rate * (1 + mde)
        import statsmodels.stats.proportion as smp
        # Calculate effect size
        es = smp.proportion_effectsize(new_rate, base_rate)
        # Calculate sample
        power_analysis = NormalIndPower()
        sample_size = power_analysis.solve_power(effect_size=es, alpha=alpha_target, power=power_target, ratio=1)
        
        st.info(f"You need at least **{int(np.ceil(sample_size)):,}** visitors per group to detect a {mde:.0%} relative uplift with {power_target:.0%} power.")
        
# -------------------------------------------------------------------------
# Gemini AI Insight Box
# -------------------------------------------------------------------------
metrics_summary = {
    "Simulated": True,
    "Groups": ["A", "B"]
}
render_gemini_chat(
    page_name="A/B Test Simulator", 
    filters=filters, 
    metrics_summary=metrics_summary
)
