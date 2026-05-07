# 🏥 Healthcare Claims Anomaly Detection Dashboard
https://neha-claims-anomaly.streamlit.app/

An interactive **Streamlit web app** that detects billing anomalies in healthcare claims data using statistical methods — built to mirror real payer analytics workflows.

## 🔍 What This Project Does

Healthcare payers process millions of claims monthly. Identifying fraudulent or erroneous billing patterns manually is impossible at scale. This dashboard automates anomaly detection:

1. **Loads** CMS-style claims data (500 claims across 50 providers)
2. **Detects** anomalies using Z-score statistical method
3. **Visualizes** patterns through 4 interactive charts
4. **Flags** suspicious claims with reason codes
5. **Exports** flagged claims to CSV for audit review

## 📊 Dashboard Features

| Feature | Description |
|---|---|
| KPI Metrics | Total claims, anomaly count, anomaly rate, total billed |
| Sidebar Filters | Filter by state, claim status, anomalies only |
| Claim Distribution | Histogram showing normal vs anomalous claims |
| Anomalies by State | Bar chart of anomaly counts per state |
| CPT Code Analysis | Top procedure codes driving anomalies |
| Claims Over Time | Time series of normal vs flagged claims |
| Flagged Claims Table | Sortable table with Z-scores and flag reasons |
| CSV Export | Download flagged claims for audit review |

## 🚨 Anomaly Detection Method

Uses **Z-score statistical analysis**:
- Calculates mean and standard deviation of all claim amounts
- Flags claims where Z-score > 2.5 (more than 2.5 standard deviations from mean)
- Labels flag reason: high claim amount or unusual units billed

## 🗂️ Project Structure

## ⚙️ Setup & Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Web App Framework | Streamlit |
| Data Processing | pandas, numpy |
| Anomaly Detection | scipy Z-score |
| Visualizations | Plotly Express |

## 🏥 Healthcare Context

- Mirrors CMS claims data structure
- References real CPT codes (99213, 72148, 93306...)
- References real ICD-10 codes (M54.5, E11.65, I10...)
- Anomaly rate of ~5% mirrors real payer fraud detection benchmarks
- Designed for prior authorization and billing audit workflows

## 👩‍💻 Author

**Neha Pannala** — AI Engineer | Healthcare & Consulting Domain  
[LinkedIn](https://linkedin.com/in/neha-pannala) · [GitHub](https://github.com/Nehareddy30)
