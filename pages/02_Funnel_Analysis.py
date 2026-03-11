import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from utils.funnel import compute_funnel_stages
from utils.gemini_chat import render_gemini_chat

st.title("Funnel Analysis")
st.markdown("Analyse customer drop-off at each stage of the purchase journey.")

if 'df_filtered' not in st.session_state:
    st.warning("Please access this page through the main app.py file.")
    st.stop()

df = st.session_state['df_filtered']
filters = st.session_state.get('global_filters', {})

if df.empty:
    st.error("No data available for the selected filters.")
    st.stop()

# -------------------------------------------------------------------------
# Segment Filters for Funnel
# -------------------------------------------------------------------------
st.markdown("#### Funnel Segmentation")
col1, col2, col3 = st.columns(3)

# Build dynamic filter options based on available data
states = ['All'] + sorted(df['customer_state'].dropna().unique().tolist())
payment_types = ['All'] + sorted(df['payment_type'].dropna().unique().tolist())

with col1:
    state_filter = st.selectbox("Customer State", states)
with col2:
    payment_filter = st.selectbox("Payment Type", payment_types)

df_funnel = df.copy()

if state_filter != 'All':
    df_funnel = df_funnel[df_funnel['customer_state'] == state_filter]
if payment_filter != 'All':
    df_funnel = df_funnel[df_funnel['payment_type'] == payment_filter]

# Compute Funnel
funnel_data = compute_funnel_stages(df_funnel)

stages = list(funnel_data.keys())
counts = list(funnel_data.values())

# -------------------------------------------------------------------------
# Visualisation: Funnel Chart
# -------------------------------------------------------------------------
if len(counts) > 0 and counts[0] > 0:
    # Find critical drop-off
    max_drop = 0
    drop_stage_idx = 0
    for i in range(1, len(counts)):
        if counts[i-1] > 0:
            drop_pct = (counts[i-1] - counts[i]) / counts[i-1]
            if drop_pct > max_drop:
                max_drop = drop_pct
                drop_stage_idx = i

    fig = go.Figure(go.Funnel(
        y=stages,
        x=counts,
        textinfo="value+percent previous",
        marker={"color": ['#0a2540', '#1c3e66', '#315d8f', '#4b7fba', '#6bb3e3', '#00d084']}
    ))

    # Add red line annotation for worst bottleneck (rough positioning for Plotly Funnels)
    if drop_stage_idx > 0:
        fig.add_annotation(
            x=counts[drop_stage_idx],
            y=stages[drop_stage_idx],
            text=f"Critical Drop ({max_drop:.0%} loss)",
            showarrow=True,
            arrowhead=1,
            arrowcolor="red",
            arrowsize=2,
            arrowwidth=2,
            font=dict(color="red", size=12)
        )

    fig.update_layout(
        template='plotly_dark',
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        title="Conversion Funnel"
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Not enough data to compute the funnel.")


# -------------------------------------------------------------------------
# Cohort Analysis Sub-Section
# -------------------------------------------------------------------------
st.markdown("---")
st.subheader("Cohort Retention Heatmap")

# Define cohort as the month of first purchase
st.markdown("Tracking what percentage of a cohort made another purchase in the months following their first.")

if not df_funnel.empty:
    df_cohort = df_funnel.copy()
    
    # Needs customer unique id to track them over time accurately
    id_col = 'customer_unique_id' if 'customer_unique_id' in df_cohort.columns else 'customer_id'

    # 1. Create CohortMonth (month of first purchase for each customer)
    df_cohort['OrderPeriod'] = df_cohort['order_purchase_timestamp'].dt.to_period('M')
    df_cohort['CohortMonth'] = df_cohort.groupby(id_col)['order_purchase_timestamp'].transform('min').dt.to_period('M')

    # 2. Group by CohortMonth and OrderPeriod and count unique customers
    cohort_data = df_cohort.groupby(['CohortMonth', 'OrderPeriod'])[id_col].nunique().reset_index()

    # 3. Calculate Cohort Index (Months since first purchase)
    # n = (year_diff * 12) + month_diff
    cohort_data['CohortIndex'] = (cohort_data['OrderPeriod'].dt.year - cohort_data['CohortMonth'].dt.year) * 12 + \
                                 (cohort_data['OrderPeriod'].dt.month - cohort_data['CohortMonth'].dt.month)

    # 4. Pivot into Heatmap Matrix
    cohort_counts = cohort_data.pivot(index='CohortMonth', columns='CohortIndex', values=id_col)

    # Convert to strings for Plotly string indexing
    cohort_counts.index = cohort_counts.index.astype(str)
    
    # 5. Calculate percentage retention
    # The first column (index 0) is the initial cohort size
    cohort_sizes = cohort_counts.iloc[:, 0]
    retention = cohort_counts.divide(cohort_sizes, axis=0) * 100

    # Limit to months 1 to 6 as per spec
    cols_to_keep = [c for c in retention.columns if 0 < c <= 6]
    
    if cols_to_keep:
        retention = retention[cols_to_keep]

        fig_cohort = px.imshow(
            retention, 
            labels=dict(x="Months Since First Purchase", y="Cohort Month", color="Retention (%)"),
            x=[str(c) for c in retention.columns],
            y=retention.index,
            text_auto='.1f',
            aspect="auto",
            color_continuous_scale=["white", "darkgreen"],
            template='plotly_dark'
        )
        
        fig_cohort.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_cohort, use_container_width=True)
    else:
        st.info("Not enough temporal data for 6-month cohort retention analysis.")
else:
    st.info("Dataset is empty. Cannot perform Cohort Analysis.")

# -------------------------------------------------------------------------
# Gemini AI Insight Box
# -------------------------------------------------------------------------
metrics_summary = {
    "Total_Visits": counts[0] if len(counts) > 0 else 0,
    "Purchasers": counts[4] if len(counts) > 4 else 0,
    "Repeat_Purchasers": counts[5] if len(counts) > 5 else 0,
    "Worst_Drop_Off_Stage": stages[drop_stage_idx] if len(stages) > drop_stage_idx else "N/A"
}

render_gemini_chat(
    page_name="Funnel Analysis", 
    filters={"state": state_filter, "payment": payment_filter, **filters}, 
    metrics_summary=metrics_summary
)
