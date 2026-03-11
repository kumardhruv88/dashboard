import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.rfm import calculate_rfm_segments
from utils.gemini_chat import render_gemini_chat

st.title("Customer Segmentation Model")
st.markdown("Segment customers using RFM analysis (Recency, Frequency, Monetary) and K-Means clustering.")

if 'df_filtered' not in st.session_state:
    st.warning("Please access this page through the main app.py file.")
    st.stop()

df = st.session_state['df_filtered']
filters = st.session_state.get('global_filters', {})

if df.empty:
    st.error("No data available for the selected filters.")
    st.stop()
    
# Compute RFM Segments
with st.spinner("Running RFM Modeling and K-Means Clustering..."):
    # Requires orders data
    if 'order_status' in df.columns and 'payment_value' in df.columns:
        # Filter for completed sales mostly, but keep all for segmentation base
        rfm_df = calculate_rfm_segments(df)
    else:
        st.error("Required columns for RFM missing.")
        st.stop()

# -------------------------------------------------------------------------
# SECTION A: 3D Scatter Plot (The Showpiece)
# -------------------------------------------------------------------------
st.subheader("3D Interactive Segment Clusters")

color_map = {
    'Champions': 'gold',
    'New Customers': 'green',
    'At-Risk': 'orange',
    'Lost Customers': 'red'
}

# Subsample for rendering speed if very large 
if len(rfm_df) > 15000:
    plot_df = rfm_df.sample(15000, random_state=42)
    st.caption("Displaying a random 15k sample for optimal 3D rendering performance.")
else:
    plot_df = rfm_df

fig_3d = px.scatter_3d(
    plot_df, 
    x='Recency', 
    y='Frequency', 
    z='Monetary', 
    color='Segment', 
    color_discrete_map=color_map,
    opacity=0.7,
    template='plotly_dark'
)
fig_3d.update_traces(marker=dict(size=3))
fig_3d.update_layout(
    margin=dict(l=0, r=0, b=0, t=0), 
    paper_bgcolor="rgba(0,0,0,0)",
    scene=dict(
        xaxis_title='Recency (Days)',
        yaxis_title='Frequency (Orders)',
        zaxis_title='Monetary (₹)',
        camera=dict(eye=dict(x=1.5, y=1.5, z=1.5))
    )
)
st.plotly_chart(fig_3d, use_container_width=True)


col1, col2 = st.columns(2)

# -------------------------------------------------------------------------
# SECTION B: Segment Distribution Pie
# -------------------------------------------------------------------------
with col1:
    st.subheader("Segment Distribution")
    seg_counts = rfm_df['Segment'].value_counts().reset_index()
    seg_counts.columns = ['Segment', 'Count']
    
    fig_pie = px.pie(
        seg_counts, 
        names='Segment', 
        values='Count',
        color='Segment',
        color_discrete_map=color_map,
        template='plotly_dark'
    )
    fig_pie.update_layout(paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_pie, use_container_width=True)

# -------------------------------------------------------------------------
# SECTION C: Segment KPI Comparison
# -------------------------------------------------------------------------
with col2:
    st.subheader("Average RFM per Segment")
    seg_kpi = rfm_df.groupby('Segment')[['Recency', 'Frequency', 'Monetary']].mean().reset_index()
    
    # We must plot them side by side but scales differ drastically.
    # Grouped bar chart with secondary y-axis if possible, or just three small charts
    # We use px.bar with facet_col or melt for grouped
    
    seg_melted = seg_kpi.melt(id_vars='Segment', var_name='Metric', value_name='Average Value')
    
    # Standardize values roughly visually or use log scale
    fig_kpi = px.bar(
        seg_melted, 
        x='Segment', 
        y='Average Value', 
        color='Metric', 
        barmode='group',
        template='plotly_dark',
        log_y=True # Essential due to Monetary vs Frequency scale differences
    )
    fig_kpi.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_kpi, use_container_width=True)

# -------------------------------------------------------------------------
# SECTION D: Customer Detail Drill-Down
# -------------------------------------------------------------------------
st.markdown("---")
st.subheader("Customer Detail Export")
selected_segment = st.selectbox("Select Segment to Drill Down:", list(color_map.keys()))

drill_df = rfm_df[rfm_df['Segment'] == selected_segment]

# We need state from main df
customer_map = df[['customer_unique_id' if 'customer_unique_id' in df.columns else 'customer_id', 'customer_state']].drop_duplicates()
drill_df = pd.merge(drill_df, customer_map, left_on=drill_df.columns[0], right_on=customer_map.columns[0], how='left')

# Drop the duplicate id col
if 'customer_unique_id' in drill_df.columns and 'customer_id' in drill_df.columns:
    pass # Handle carefully if needed
    
st.dataframe(drill_df.head(50), use_container_width=True)

csv_data = drill_df.to_csv(index=False).encode('utf-8')
st.download_button(
    label=f"Download {selected_segment} List (CSV)",
    data=csv_data,
    file_name=f'segment_{selected_segment.replace(" ", "_")}.csv',
    mime='text/csv'
)

# -------------------------------------------------------------------------
# Gemini AI Insight Box
# -------------------------------------------------------------------------
biggest_segment = seg_counts.iloc[0]['Segment'] if not seg_counts.empty else "N/A"
champs_count = rfm_df[rfm_df['Segment']=='Champions'].shape[0]

metrics_summary = {
    "Total_Customers": len(rfm_df),
    "Largest_Segment": biggest_segment,
    "Champions_Count": champs_count,
    "At_Risk_Count": rfm_df[rfm_df['Segment']=='At-Risk'].shape[0]
}

render_gemini_chat(
    page_name="Customer Segmentation", 
    filters={"viewing_segment": selected_segment, **filters}, 
    metrics_summary=metrics_summary
)
