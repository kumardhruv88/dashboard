import pandas as pd

def compute_funnel_stages(df: pd.DataFrame) -> dict:
    """
    Computes user drop-offs at each funnel stage based on the dataset.
    Returns a dictionary of stage names to counts.
    """
    id_col = 'customer_unique_id' if 'customer_unique_id' in df.columns else 'customer_id'
    
    # Stage 1: Website Visits (Simulated as 3x unique customers)
    unique_customers = df[id_col].nunique()
    visits = unique_customers * 3

    # Stage 2: Product Views (Customers with at least one order_item)
    # df already has order_items merged. If price/product_id is not null, they viewed/added.
    # We consider all unique customers in the orders dataset who have an item attached.
    product_viewers = df.dropna(subset=['product_id'])[id_col].nunique()

    # Stage 3: Cart Additions (status != created)
    # If they are in orders DB, they created a cart. Let's assume 'created' means abandoned cart,
    # and anything else means they proceeded.
    cart_adders = df[df['order_status'] != 'created'][id_col].nunique()

    # Stage 4: Checkout Initiated (Has payment record)
    # Payment_value > 0
    checkout_initiators = df[df['payment_value'] > 0][id_col].nunique()

    # Stage 5: Purchase Completed (delivered or shipped)
    purchasers = df[df['order_status'].isin(['delivered', 'shipped'])][id_col].nunique()

    # Stage 6: Repeat Purchase (Appears > 1 in orders table)
    # Need to group by customer id and count unique orders.
    order_counts = df.groupby(id_col)['order_id'].nunique()
    repeaters = (order_counts > 1).sum()

    funnel_data = {
        'Website Visits (Estimated)': visits,
        'Product Views': product_viewers,
        'Cart Additions': cart_adders,
        'Checkout Initiated': checkout_initiators,
        'Purchase Completed': purchasers,
        'Repeat Purchase': repeaters
    }

    return funnel_data
