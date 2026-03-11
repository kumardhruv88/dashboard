import pandas as pd
import streamlit as st
import os

@st.cache_data(ttl=3600)
def load_and_merge_data() -> pd.DataFrame:
    """
    Loads all 8 Olist CSVs from the data folder, merges them into a master DataFrame,
    parses timestamps, creates derived columns, and translates product categories.
    Returns the master DataFrame.
    """
    data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
    
    # 1. Load DataFrames
    df_orders = pd.read_csv(os.path.join(data_dir, 'olist_orders_dataset.csv'))
    df_items = pd.read_csv(os.path.join(data_dir, 'olist_order_items_dataset.csv'))
    df_customers = pd.read_csv(os.path.join(data_dir, 'olist_customers_dataset.csv'))
    df_products = pd.read_csv(os.path.join(data_dir, 'olist_products_dataset.csv'))
    df_payments = pd.read_csv(os.path.join(data_dir, 'olist_order_payments_dataset.csv'))
    df_reviews = pd.read_csv(os.path.join(data_dir, 'olist_order_reviews_dataset.csv'))
    df_sellers = pd.read_csv(os.path.join(data_dir, 'olist_sellers_dataset.csv'))
    df_translation = pd.read_csv(os.path.join(data_dir, 'product_category_name_translation.csv'))

    # 2. Merge DataFrames
    # Base: orders + customers
    df_master = pd.merge(df_orders, df_customers, on='customer_id', how='left')
    
    # Add items
    df_master = pd.merge(df_master, df_items, on='order_id', how='left')
    
    # Add products
    df_master = pd.merge(df_master, df_products, on='product_id', how='left')
    
    # Add sellers
    df_master = pd.merge(df_master, df_sellers, on='seller_id', how='left')
    
    # Add payments (group by order_id first to avoid exploding rows if multiple payments exist per item)
    # The specification says "orders -> payments via order_id". 
    # For revenue calculation, we'll keep item level and attach the *total* payment per order, or just sum it later.
    # Let's attach payments directly. (Warning: multiple payments per order * multiple items per order = Cartesian product risk)
    # Better approach: group payments by order_id to get total payment value per order, then merge.
    df_payments_grouped = df_payments.groupby('order_id', as_index=False).agg({
        'payment_value': 'sum',
        'payment_type': 'first'
    })
    df_master = pd.merge(df_master, df_payments_grouped, on='order_id', how='left')

    # Add reviews (group by order_id to take the mean score to avoid Cartesian product)
    df_reviews_grouped = df_reviews.groupby('order_id', as_index=False)['review_score'].mean()
    df_master = pd.merge(df_master, df_reviews_grouped, on='order_id', how='left')

    # Translate product category names
    df_master = pd.merge(df_master, df_translation, on='product_category_name', how='left')
    
    # 3. Parse Timestamps
    date_cols = [
        'order_purchase_timestamp', 
        'order_approved_at', 
        'order_delivered_carrier_date', 
        'order_delivered_customer_date', 
        'order_estimated_delivery_date'
    ]
    for col in date_cols:
        df_master[col] = pd.to_datetime(df_master[col])

    # 4. Create Derived Columns
    # delivery_days (difference between delivered date and purchase date)
    df_master['delivery_days'] = (df_master['order_delivered_customer_date'] - df_master['order_purchase_timestamp']).dt.days
    
    # is_late (boolean, delivered after estimated date)
    df_master['is_late'] = df_master['order_delivered_customer_date'] > df_master['order_estimated_delivery_date']
    
    # order_month (month-year extracted from purchase timestamp)
    df_master['order_month'] = df_master['order_purchase_timestamp'].dt.to_period('M').dt.strftime('%Y-%m')
    
    # revenue (price + freight_value) - done at item level
    df_master['revenue'] = df_master['price'] + df_master['freight_value']

    # We will let the individual pages handle dropping "cancelled" / "unavailable" 
    # as the funnel page needs them. We return the full master dataframe.

    return df_master
