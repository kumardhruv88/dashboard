# RetailPulse: E-Commerce Analytics Intelligence Dashboard

RetailPulse is a fully interactive, multi-page data analytics web application
built using Streamlit. It simulates a real-world business intelligence dashboard
used by data analysts at top-tier e-commerce companies. It ingests 100,000+ real
transactional records (from the Olist dataset) and renders dynamic, interactive
visualizations.

## Key Features

- **Executive Overview**: KPI metric cards and monthly revenue races.
- **Funnel Analysis**: Drop-off stage calculations with cohort retention.
- **Product Intelligence**: Treemaps and elasticity curves identifying top
  performers.
- **Customer Segmentation**: RFM scoring and 3D K-Means clustering.
- **A/B Test Simulator**: Controlled statistical experiment engine with power
  calculation.
- **Geospatial Map**: 3D extruded pydeck maps and trade routes across Brazil.
- **AI Analyst**: Gemini 2.0 Pro seamlessly embedded into every page for
  real-time querying.

## Tech Stack

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-239120?style=for-the-badge&logo=plotly&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/scikit--learn-%23F7931E.svg?style=for-the-badge&logo=scikit-learn&logoColor=white)

## Getting Started

1. Clone the repository.
2. Install dependencies: `pip install -r requirements.txt`
3. Unzip the Kaggle Olist Dataset CSVs into the `data/` folder.
4. Create a `.streamlit/secrets.toml` file and add your `GEMINI_API_KEY`.
5. Run the app: `streamlit run app.py`

## Live Deployment

Deploy this directly on Streamlit Community Cloud connecting your GitHub repo.
