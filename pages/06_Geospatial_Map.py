import streamlit as st
import pandas as pd
import pydeck as pdk
import plotly.express as px
from utils.gemini_chat import render_gemini_chat

st.title("Geospatial Delivery & Trade Map")
st.markdown("Visualise where orders originate, delivery performance, and seller-to-customer flows across Brazil.")

if 'df_filtered' not in st.session_state:
    st.warning("Please access this page through the main app.py file.")
    st.stop()

df = st.session_state['df_filtered']
filters = st.session_state.get('global_filters', {})

if df.empty or 'customer_state' not in df.columns:
    st.error("No valid geospatial data available for the selected filters.")
    st.stop()

# -------------------------------------------------------------------------
# Centroid Helper
# -------------------------------------------------------------------------
# Approximate centroid coordinates for the 27 Brazilian states
STATE_CENTROIDS = {
    'AC': [-8.77, -70.55], 'AL': [-9.62, -36.82], 'AM': [-3.47, -65.1], 'AP': [1.41, -51.77],
    'BA': [-13.29, -41.71], 'CE': [-5.20, -39.53], 'DF': [-15.83, -47.86], 'ES': [-19.19, -40.34],
    'GO': [-15.98, -49.86], 'MA': [-5.42, -45.44], 'MG': [-18.10, -44.38], 'MS': [-20.51, -54.54],
    'MT': [-12.64, -55.42], 'PA': [-3.79, -52.48], 'PB': [-7.28, -36.72], 'PE': [-8.38, -37.86],
    'PI': [-7.08, -43.08], 'PR': [-24.89, -51.55], 'RJ': [-22.84, -43.15], 'RN': [-5.81, -36.59],
    'RO': [-10.83, -63.34], 'RR': [1.99, -61.33], 'RS': [-30.17, -53.50], 'SC': [-27.45, -50.95],
    'SE': [-10.57, -37.45], 'SP': [-23.55, -46.64], 'TO': [-10.25, -48.25]
}

# -------------------------------------------------------------------------
# Base Data Aggregation
# -------------------------------------------------------------------------
geo_df = df.groupby('customer_state').agg(
    orders=('order_id', 'nunique'),
    revenue=('revenue', 'sum'),
    avg_delivery=('delivery_days', 'mean')
).reset_index()

# Merge coords
geo_df['lat'] = geo_df['customer_state'].map(lambda x: STATE_CENTROIDS.get(x, [0, 0])[0])
geo_df['lon'] = geo_df['customer_state'].map(lambda x: STATE_CENTROIDS.get(x, [0, 0])[1])

# Filter valid coords
geo_df = geo_df[geo_df['lat'] != 0]

# -------------------------------------------------------------------------
# SECTION A & B: Choropleth (via Plotly) for Density/Delivery
# -------------------------------------------------------------------------
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("2D Heatmap (State Level)")
    view_type = st.radio("Select View:", ["Order Volume", "Delivery Performance"])

    # We use px.scatter_geo focused on South America / Brazil as Olist state geojson is complex to bundle dynamically
    # Alternative for states is px.choropleth, requires geojson. We fall back to scatter_geo scaled by size
    
    if view_type == "Order Volume":
        c_scale = 'Blues'
        c_col = 'orders'
    else:
        c_scale = 'Reds'
        c_col = 'avg_delivery'

    fig_geo = px.scatter_geo(
        geo_df,
        lat="lat",
        lon="lon",
        color=c_col,
        size="orders" if view_type == "Delivery Performance" else c_col,
        hover_name="customer_state",
        hover_data={"orders": True, "revenue": True, "avg_delivery": True, "lat": False, "lon": False},
        color_continuous_scale=c_scale,
        scope='south america',
        template='plotly_dark'
    )
    fig_geo.update_geos(fitbounds="locations", visible=False, showcountries=True, countrycolor="DimGray")
    fig_geo.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig_geo, use_container_width=True)


with col2:
    st.subheader("3D Isometric Bar Map (PyDeck)")
    st.markdown("Bars extruded proportionally to order volume.")
    
    # -------------------------------------------------------------------------
    # SECTION C: 3D Bar Map via PyDeck
    # -------------------------------------------------------------------------
    # Scale elevation slightly to look good visually
    layer = pdk.Layer(
        "ColumnLayer",
        data=geo_df,
        get_position=["lon", "lat"],
        get_elevation="orders",
        elevation_scale=50,
        radius=50000,
        get_fill_color=["avg_delivery * 10", 140, 255, 140],
        pickable=True,
        auto_highlight=True,
    )

    # Initial viewport over Brazil
    view_state = pdk.ViewState(
        longitude=-53.2,
        latitude=-14.2,
        zoom=3,
        pitch=45,
        bearing=0,
    )

    tooltip = {
        "html": "<b>State:</b> {customer_state} <br/> <b>Orders:</b> {orders} <br/> <b>Revenue:</b> ₹{revenue} <br/> <b>Avg Delivery:</b> {avg_delivery} days",
        "style": {"background": "grey", "color": "white", "font-family": '"Helvetica Neue", Arial', "z-index": "10000"}
    }

    r = pdk.Deck(
        layers=[layer],
        initial_view_state=view_state,
        map_style="mapbox://styles/mapbox/dark-v10",
        tooltip=tooltip
    )
    st.pydeck_chart(r, use_container_width=True)


# -------------------------------------------------------------------------
# SECTION D: Seller to Customer Flow Arcs
# -------------------------------------------------------------------------
st.markdown("---")
st.subheader("Trade Routes (Seller to Customer Flow)")
st.markdown("Visualising network flow. Sub-sampled for rendering performance.")

# Build flow dataframe
if 'seller_state' in df.columns:
    flow_df = df.dropna(subset=['seller_state', 'customer_state', 'revenue']).copy()
    
    # Needs lat/lon for seller and customer
    flow_df['s_lat'] = flow_df['seller_state'].map(lambda x: STATE_CENTROIDS.get(x, [0, 0])[0])
    flow_df['s_lon'] = flow_df['seller_state'].map(lambda x: STATE_CENTROIDS.get(x, [0, 0])[1])
    flow_df['c_lat'] = flow_df['customer_state'].map(lambda x: STATE_CENTROIDS.get(x, [0, 0])[0])
    flow_df['c_lon'] = flow_df['customer_state'].map(lambda x: STATE_CENTROIDS.get(x, [0, 0])[1])
    
    flow_df = flow_df[(flow_df['s_lat'] != 0) & (flow_df['c_lat'] != 0)]
    
    # Subsample if too large as per spec (>5000 unique paths)
    if len(flow_df) > 5000:
        flow_df = flow_df.sample(5000, random_state=42)
        st.caption("Displaying a random 5,000 route sample for performance.")
        
    # Color logic
    def get_rgb(val):
        if val < 50: return [0, 212, 255, 200]    # Blue (low value)
        elif val < 150: return [255, 215, 0, 200] # Yellow (medium)
        else: return [255, 0, 0, 200]             # Red (high)
        
    flow_df['color'] = flow_df['revenue'].apply(get_rgb)
    
    arc_layer = pdk.Layer(
        "ArcLayer",
        data=flow_df,
        get_source_position=["s_lon", "s_lat"],
        get_target_position=["c_lon", "c_lat"],
        get_source_color="color",
        get_target_color="color",
        auto_highlight=True,
        width_scale=0.0001,
        get_width="revenue",
        width_min_pixels=1,
        width_max_pixels=5,
        pickable=True
    )
    
    arc_tooltip = {
        "html": "<b>Route:</b> {seller_state} -> {customer_state} <br/> <b>Revenue:</b> ₹{revenue}",
        "style": {"background": "grey", "color": "white", "z-index": "10000"}
    }
    
    r_arc = pdk.Deck(
        layers=[arc_layer],
        initial_view_state=pdk.ViewState(longitude=-53.2, latitude=-14.2, zoom=3, pitch=30),
        map_style="mapbox://styles/mapbox/dark-v10",
        tooltip=arc_tooltip
    )
    st.pydeck_chart(r_arc, use_container_width=True)

else:
    st.info("Seller data not available for arc map.")
    
# -------------------------------------------------------------------------
# Gemini AI Insight Box
# -------------------------------------------------------------------------
metrics_summary = {
    "Total_Regions_Served": geo_df['customer_state'].nunique(),
    "Highest_Order_Volume_State": geo_df.iloc[geo_df['orders'].argmax()]['customer_state'] if not geo_df.empty else "N/A"
}
render_gemini_chat(
    page_name="Geospatial Map", 
    filters=filters, 
    metrics_summary=metrics_summary
)
