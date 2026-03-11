import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

def calculate_rfm_segments(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes RFM scores for customers and applies K-Means clustering.
    Returns a dataframe of unique customers with their Recency, Frequency, Monetary values,
    RFM_Score string, and K-Means Segment label.
    """
    
    # 1. Compute RFM values
    # Recency: days since last order relative to the most recent date in dataset
    max_date = df['order_purchase_timestamp'].max()
    
    # Group by customer_id
    # We use customer_id, though in Olist, each customer_id is technically a single order
    # For a real RFM analysis we'd use customer_unique_id, let's see if customer_unique_id is available.
    # The spec mentions "percentage of customer_ids that appear more than once" -> meaning we should 
    # check for customer_unique_id from olist_customers_dataset. Let's assume customer_unique_id is 
    # available in df_master. If not, customer_id will be used.
    
    id_col = 'customer_unique_id' if 'customer_unique_id' in df.columns else 'customer_id'

    rfm = df.groupby(id_col).agg(
        last_order_date=('order_purchase_timestamp', 'max'),
        Frequency=('order_id', 'nunique'),
        Monetary=('payment_value', 'sum')  # This sum might be inflated if there are multiple items per order due to our join. Let's use max payment_value per order then sum.
    ).reset_index()
    
    # Let's cleanly calculate Monetary to avoid duplication from items join
    # Get total payment value per unique order
    order_payments = df.drop_duplicates(subset=['order_id'])[['order_id', id_col, 'payment_value']]
    monetary_df = order_payments.groupby(id_col)['payment_value'].sum().reset_index()
    monetary_df.rename(columns={'payment_value': 'Monetary_Clean'}, inplace=True)
    
    rfm = pd.merge(rfm, monetary_df, on=id_col)
    rfm['Monetary'] = rfm['Monetary_Clean']
    rfm.drop(columns=['Monetary_Clean'], inplace=True)

    rfm['Recency'] = (max_date - rfm['last_order_date']).dt.days

    # 2. Scoring 1 to 5
    # Recency: lower is better (5 is best)
    rfm['R_Score'] = pd.qcut(rfm['Recency'], q=5, labels=[5, 4, 3, 2, 1], duplicates='drop')
    
    # Frequency: higher is better (5 is best). Need rank to handle ties in low frequencies.
    # Many customers have 1 order, causing qcut to fail with duplicate bin edges. 
    # We use rank(method='first') or simple bins if frequency variance is low.
    rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5])
    
    # Monetary: higher is better
    rfm['M_Score'] = pd.qcut(rfm['Monetary'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5])
    
    # Create RFM_Score string
    rfm['RFM_Score'] = rfm['R_Score'].astype(str) + rfm['F_Score'].astype(str) + rfm['M_Score'].astype(str)

    # 3. K-Means Clustering
    scaler = StandardScaler()
    rfm_scaled = scaler.fit_transform(rfm[['Recency', 'Frequency', 'Monetary']])
    
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    rfm['Cluster'] = kmeans.fit_predict(rfm_scaled)
    
    # 4. Label clusters based on logic
    # Compute mean R, F, M for each cluster to label them dynamically
    cluster_means = rfm.groupby('Cluster')[['Recency', 'Frequency', 'Monetary']].mean()
    
    # Logic: 
    # Champions: High F & M, Low R
    # New Customers: High R (low days, meaning recently bought), Low F
    # At-Risk: High R (high days), Low F
    # Lost: Highest R (highest days)

    # We can assign based on R and F means
    # Sort by Recency mean descending. 
    # Highest Recency mean = "Lost Customers"
    # Lowest Recency mean = "Champions" (if high F) or "New Customers" (if low F)
    # Let's assign programmatically or statically based on standard Olist dataset behavior
    
    # For robust labeling assignment based on specification:
    # 1. Sort clusters by Recency value (higher means older)
    ordered_clusters = cluster_means.sort_values(by='Recency')
    c_new_or_champ = ordered_clusters.index[0:2] # Two lowest recency
    c_risk_or_lost = ordered_clusters.index[2:4] # Two highest recency
    
    # Distinguish Champions and New by Frequency
    if cluster_means.loc[c_new_or_champ[0], 'Frequency'] > cluster_means.loc[c_new_or_champ[1], 'Frequency']:
        champ_id = c_new_or_champ[0]
        new_id = c_new_or_champ[1]
    else:
        champ_id = c_new_or_champ[1]
        new_id = c_new_or_champ[0]
        
    # Distinguish At-Risk and Lost by Recency (Lost has highest Recency)
    if cluster_means.loc[c_risk_or_lost[0], 'Recency'] > cluster_means.loc[c_risk_or_lost[1], 'Recency']:
        lost_id = c_risk_or_lost[0]
        risk_id = c_risk_or_lost[1]
    else:
        lost_id = c_risk_or_lost[1]
        risk_id = c_risk_or_lost[0]

    label_map = {
        champ_id: 'Champions',
        new_id: 'New Customers',
        risk_id: 'At-Risk',
        lost_id: 'Lost Customers'
    }

    rfm['Segment'] = rfm['Cluster'].map(label_map)
    
    return rfm
