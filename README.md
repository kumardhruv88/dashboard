<div align="center">

<img src="https://img.shields.io/badge/RetailPulse-E--Commerce%20Intelligence-FF4B4B?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHBhdGggZmlsbD0id2hpdGUiIGQ9Ik0xMiAyQzYuNDggMiAyIDYuNDggMiAxMnM0LjQ4IDEwIDEwIDEwIDEwLTQuNDggMTAtMTBTMTcuNTIgMiAxMiAyek0xMSAxN0g5VjdoMnYxMHptNCAwaC0yVjdoMnYxMHoiLz48L3N2Zz4=&logoColor=white" alt="RetailPulse"/>

# RetailPulse

### E-Commerce Analytics Intelligence Dashboard

*A production-grade business intelligence platform powered by real transactional data, interactive visualizations, and AI-driven insights*

<br/>

[![Python](https://img.shields.io/badge/Python_3.10+-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![Plotly](https://img.shields.io/badge/Plotly-239120?style=for-the-badge&logo=plotly&logoColor=white)](https://plotly.com)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org)
[![Google Gemini](https://img.shields.io/badge/Gemini_2.0_Pro-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://deepmind.google/technologies/gemini/)

<br/>

[![License: MIT](https://img.shields.io/badge/License-MIT-22c55e.svg?style=flat-square)](LICENSE)
[![Streamlit Cloud](https://img.shields.io/badge/Deploy-Streamlit_Cloud-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/cloud)
[![Dataset: Olist](https://img.shields.io/badge/Dataset-Olist_100K%2B_Records-0ea5e9?style=flat-square&logo=kaggle&logoColor=white)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](CONTRIBUTING.md)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Configuration](#️-configuration)
- [Dashboard Pages](#-dashboard-pages)
- [Deployment](#-deployment)
- [Contributing](#-contributing)

---

## 🔭 Overview

**RetailPulse** is a fully interactive, multi-page data analytics web application built to simulate a real-world business intelligence platform used by analysts at top-tier e-commerce companies. It ingests **100,000+ transactional records** from the [Olist Brazilian E-Commerce Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and renders rich, dynamic visualizations across seven specialized analytical modules.

From executive KPI dashboards to geospatial trade routes and AI-powered querying, RetailPulse delivers the analytical depth of an enterprise BI tool — without the enterprise price tag.

```
100,000+ Orders  ·  96,000+ Customers  ·  3,000+ Sellers  ·  73 Product Categories
```

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 📊 Executive Overview
KPI metric cards, MoM trend lines, and animated monthly revenue race charts for C-suite reporting at a glance.

### 🔻 Funnel Analysis
Multi-stage drop-off visualizations with configurable cohort retention curves, identifying where customers disengage.

### 🌳 Product Intelligence
Interactive treemaps and price elasticity curves that surface top-performing SKUs and revenue-driving categories.

### 🧑‍🤝‍🧑 Customer Segmentation
Full RFM (Recency, Frequency, Monetary) scoring pipeline with 3D K-Means clustering rendered in interactive Plotly 3D scatter plots.

</td>
<td width="50%">

### 🧪 A/B Test Simulator
A controlled statistical experiment engine with configurable sample sizes, conversion rates, and automatic power calculations and significance testing.

### 🗺️ Geospatial Map
3D extruded column maps via PyDeck, visualizing order density and seller-to-buyer trade routes across Brazil.

### 🤖 AI Analyst
**Gemini 2.0 Pro** embedded natively into every dashboard page — query your data in plain English and receive context-aware insights in real time.

</td>
</tr>
</table>

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend / App Framework** | [![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io) |
| **Data Manipulation** | [![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat-square&logo=pandas&logoColor=white)](https://pandas.pydata.org) [![NumPy](https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white)](https://numpy.org) |
| **Visualizations** | [![Plotly](https://img.shields.io/badge/Plotly-239120?style=flat-square&logo=plotly&logoColor=white)](https://plotly.com) [![PyDeck](https://img.shields.io/badge/PyDeck-FF6B6B?style=flat-square&logo=mapbox&logoColor=white)](https://pydeck.gl) |
| **Machine Learning** | [![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikit-learn&logoColor=white)](https://scikit-learn.org) |
| **Statistical Testing** | [![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?style=flat-square&logo=scipy&logoColor=white)](https://scipy.org) |
| **AI / LLM** | [![Google Gemini](https://img.shields.io/badge/Gemini_2.0_Pro-4285F4?style=flat-square&logo=google&logoColor=white)](https://deepmind.google/technologies/gemini/) |
| **Language** | [![Python](https://img.shields.io/badge/Python_3.10+-3670A0?style=flat-square&logo=python&logoColor=ffdd54)](https://python.org) |
| **Deployment** | [![Streamlit Cloud](https://img.shields.io/badge/Streamlit_Cloud-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/cloud) |

---

## 📁 Project Structure

```
retailpulse/
│
├── app.py                          # Main Streamlit entry point
├── requirements.txt                # Python dependencies
│
├── data/                           # Olist CSV dataset files (git-ignored)
│   ├── olist_orders_dataset.csv
│   ├── olist_order_items_dataset.csv
│   ├── olist_customers_dataset.csv
│   ├── olist_products_dataset.csv
│   ├── olist_sellers_dataset.csv
│   └── ...
│
├── pages/                          # Streamlit multi-page modules
│   ├── 01_executive_overview.py
│   ├── 02_funnel_analysis.py
│   ├── 03_product_intelligence.py
│   ├── 04_customer_segmentation.py
│   ├── 05_ab_test_simulator.py
│   ├── 06_geospatial_map.py
│   └── 07_ai_analyst.py
│
├── utils/                          # Shared helper modules
│   ├── data_loader.py
│   ├── rfm.py
│   ├── clustering.py
│   └── gemini_client.py
│
└── .streamlit/
    ├── config.toml                 # Theme & layout config
    └── secrets.toml                # API keys (git-ignored)
```

---

## 🚀 Getting Started

### Prerequisites

- Python **3.10+**
- A [Kaggle account](https://www.kaggle.com/) to download the dataset
- A [Google AI Studio](https://aistudio.google.com/) API key for the Gemini AI Analyst

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/retailpulse.git
cd retailpulse
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Download the Dataset

Download the [Olist Brazilian E-Commerce Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) from Kaggle and unzip all CSV files into the `data/` directory:

```bash
mkdir -p data
# Move or unzip downloaded CSVs into ./data/
```

### 4. Configure Secrets

Create `.streamlit/secrets.toml` and add your Gemini API key:

```toml
# .streamlit/secrets.toml
GEMINI_API_KEY = "your_gemini_api_key_here"
```

> ⚠️ **Never commit** `secrets.toml` to version control. It is already in `.gitignore`.

### 5. Run the App

```bash
streamlit run app.py
```

Open your browser to `http://localhost:8501` — the dashboard will load automatically. 🎉

---

## ⚙️ Configuration

Customize the app theme and layout via `.streamlit/config.toml`:

```toml
[theme]
primaryColor        = "#FF4B4B"
backgroundColor     = "#0E1117"
secondaryBackgroundColor = "#1A1F2C"
textColor           = "#FAFAFA"
font                = "sans serif"

[server]
maxUploadSize = 200
```

---

## 📄 Dashboard Pages

| Page | Module | Description |
|---|---|---|
| 🏠 **Executive Overview** | `01_executive_overview.py` | Revenue KPIs, order volume, AOV, NPS trends |
| 🔻 **Funnel Analysis** | `02_funnel_analysis.py` | Stage-by-stage drop-off and cohort retention |
| 🌳 **Product Intelligence** | `03_product_intelligence.py` | Category treemaps, elasticity curves, top SKUs |
| 🧑‍🤝‍🧑 **Customer Segmentation** | `04_customer_segmentation.py` | RFM scoring, 3D K-Means clustering |
| 🧪 **A/B Test Simulator** | `05_ab_test_simulator.py` | Statistical significance engine, power analysis |
| 🗺️ **Geospatial Map** | `06_geospatial_map.py` | 3D PyDeck maps, trade routes across Brazil |
| 🤖 **AI Analyst** | `07_ai_analyst.py` | Gemini 2.0 Pro natural-language data querying |

---

## ☁️ Deployment

Deploy RetailPulse to **Streamlit Community Cloud** in minutes:

1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and connect your repo.
3. Set the main file path to `app.py`.
4. Add your `GEMINI_API_KEY` under **Advanced Settings → Secrets**.
5. Click **Deploy** — your app will be live at `https://your-app.streamlit.app`.

```
🟢  No server management  ·  Free tier available  ·  Auto-redeploys on git push
```

---

## 🤝 Contributing

Contributions are welcome! To get started:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m 'feat: add your feature'`
4. Push to the branch: `git push origin feature/your-feature`
5. Open a Pull Request

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for our code of conduct and development guidelines.

---

## 📜 License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for details.

---

<div align="center">

Made with ❤️ using [Streamlit](https://streamlit.io) · Powered by [Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) data · AI by [Google Gemini](https://deepmind.google/technologies/gemini/)

⭐ **Star this repo** if you found it useful!

</div>
