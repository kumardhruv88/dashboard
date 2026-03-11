import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.gemini_chat import render_gemini_chat

st.title("Product Intelligence")
st.markdown("Drill into which products and categories are driving revenue and satisfaction.")

if 'df_filtered' not in st.session_state:
    st.warning("Please access this page through the main app.py file.")
    st.stop()

df = st.session_state['df_filtered']
filters = st.session_state.get('global_filters', {})

if df.empty:
    st.error("No data available for the selected filters.")
    st.stop()

# -------------------------------------------------------------------------
# SECTION A: Category Revenue Treemap
# -------------------------------------------------------------------------
st.subheader("Category & Product Revenue Treemap")
st.markdown("Size = Total Revenue | Colour = Average Review Score (Green = High, Red = Low)")

# We need a clean df dropping nans on category and productId
df_tree = df.dropna(subset=['product_category_name_english', 'product_id', 'revenue', 'review_score'])

# Group by Category, then Product
tree_data = df_tree.groupby(['product_category_name_english', 'product_id']).agg(
    total_revenue=('revenue', 'sum'),
    avg_review=('review_score', 'mean')
).reset_index()

# Filter to top categories for render performance if too large
# The spec says "Use px.treemap with path set to [product_category_name, product_id]".
# With 32k unique products, the treemap will crash standard Plotly DOM rendering. 
# We'll select Top 10 categories, and top 50 products per category
top_cats = tree_data.groupby('product_category_name_english')['total_revenue'].sum().nlargest(10).index
tree_data_top = tree_data[tree_data['product_category_name_english'].isin(top_cats)]
tree_data_top = tree_data_top.sort_values(by=['product_category_name_english', 'total_revenue'], ascending=[True, False])
tree_data_top = tree_data_top.groupby('product_category_name_english').head(50)

if not tree_data_top.empty:
    fig_tree = px.treemap(
        tree_data_top,
        path=[px.Constant("All Categories"), 'product_category_name_english', 'product_id'],
        values='total_revenue',
        color='avg_review',
        color_continuous_scale=['red', 'yellow', 'green'],
        color_continuous_midpoint=3.5,
        template='plotly_dark'
    )
    fig_tree.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(t=30, l=0, r=0, b=0))
    st.plotly_chart(fig_tree, use_container_width=True)
else:
    st.info("Not enough data to render treemap.")

# Interactive filter section based on simple text search (simulate click filter)
selected_cat_for_drill = st.selectbox(
    "Filter below charts by Category (Simulated Treemap Click):", 
    ['All'] + sorted(df['product_category_name_english'].dropna().unique().tolist())
)

df_drill = df if selected_cat_for_drill == 'All' else df[df['product_category_name_english'] == selected_cat_for_drill]

# -------------------------------------------------------------------------
# SECTION B: Top and Bottom Products
# -------------------------------------------------------------------------
st.markdown("---")
st.subheader("Product Performance Table")

# Search box
search_query = st.text_input("Search by Product ID or Category Name:")

# Create agg table
product_perf = df_drill.groupby(['product_id', 'product_category_name_english']).agg(
    total_revenue=('revenue', 'sum'),
    total_orders=('order_id', 'nunique'),
    avg_review=('review_score', 'mean')
).reset_index()

if search_query:
    product_perf = product_perf[
        product_perf['product_id'].str.contains(search_query, case=False, na=False) |
        product_perf['product_category_name_english'].str.contains(search_query, case=False, na=False)
    ]

top_10_rev = product_perf.nlargest(10, 'total_revenue')
bottom_10_rev = product_perf[product_perf['total_orders'] > 5].nsmallest(10, 'avg_review') # Require >5 orders to avoid noise

def style_review(val):
    if pd.isna(val): return ''
    if val > 4: return 'background-color: rgba(0, 255, 0, 0.2)'
    elif 3 <= val <= 4: return 'background-color: rgba(255, 255, 0, 0.2)'
    else: return 'background-color: rgba(255, 0, 0, 0.2)'

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Top 10 by Revenue**")
    st.dataframe(top_10_rev.style.map(style_review, subset=['avg_review']), use_container_width=True)

with col2:
    st.markdown("**Bottom 10 by Review Score (Min 5 orders)**")
    st.dataframe(bottom_10_rev.style.map(style_review, subset=['avg_review']), use_container_width=True)

# -------------------------------------------------------------------------
# SECTION C: Price vs Review Score Scatter
# -------------------------------------------------------------------------
st.markdown("---")
st.subheader("Price vs. Review Score Scatter")
st.markdown("Do more expensive products get better or worse reviews?")

if not product_perf.empty:
    fig_scatter = px.scatter(
        product_perf, 
        x='total_revenue', 
        y='avg_review', 
        size='total_orders', 
        color='product_category_name_english',
        trendline="ols",
        template='plotly_dark',
        labels={'total_revenue': 'Price/Revenue Vol', 'avg_review': 'Average Review Score'}
    )
    # Using scattergl for performance with large data implicitly via px config in general, 
    # but since data is aggregated, it's small enough.
    fig_scatter.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
    st.plotly_chart(fig_scatter, use_container_width=True)


# -------------------------------------------------------------------------
# SECTION D: Delivery Performance by Category
# -------------------------------------------------------------------------
st.markdown("---")
st.subheader("Delivery Performance by Category")

cat_delivery = df_drill.groupby('product_category_name_english')['delivery_days'].mean().reset_index()
cat_delivery = cat_delivery.sort_values(by='delivery_days')
overall_avg_delivery = df['delivery_days'].mean()

if not cat_delivery.empty:
    fig_del = px.bar(
        cat_delivery, 
        x='product_category_name_english', 
        y='delivery_days',
        template='plotly_dark'
    )
    # Target line at overall avg
    fig_del.add_hline(y=overall_avg_delivery, line_dash="dash", line_color="red", 
                      annotation_text=f"Global Average: {overall_avg_delivery:.1f} days")
    fig_del.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", xaxis_tickangle=-45)
    st.plotly_chart(fig_del, use_container_width=True)


# -------------------------------------------------------------------------
# SECTION E: Price Elasticity Curve
# -------------------------------------------------------------------------
st.markdown("---")
st.subheader("Price Elasticity Curve")
st.markdown("Order volume across ₹50 price buckets.")

# Group products into price buckets
df_price = df_drill.dropna(subset=['price']).copy()
df_price['price_bucket'] = pd.cut(df_price['price'], bins=range(0, int(df_price['price'].max()) + 50, 50))
elasticity = df_price.groupby('price_bucket')['order_id'].nunique().reset_index()
elasticity['price_bucket_str'] = elasticity['price_bucket'].astype(str)

if not elasticity.empty:
    fig_elast = px.line(
        elasticity, 
        x='price_bucket_str', 
        y='order_id',
        markers=True,
        template='plotly_dark',
        labels={'price_bucket_str': 'Price Bucket (₹)', 'order_id': 'Total Orders Volume'}
    )
    fig_elast.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_elast, use_container_width=True)

# -------------------------------------------------------------------------
# Gemini AI Insight Box
# -------------------------------------------------------------------------
metrics_summary = {
    "Top_Revenue_Product": top_10_rev['product_id'].iloc[0] if not top_10_rev.empty else "N/A",
    "Overall_Avg_Delivery": overall_avg_delivery
}

render_gemini_chat(
    page_name="Product Intelligence", 
    filters={"drill_category": selected_cat_for_drill, **filters}, 
    metrics_summary=metrics_summary
)
