# 🍬 Nassau Candy Distributor - Product Line Profitability Analysis

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://nassau-candy.streamlit.app)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An interactive, enterprise-grade Streamlit dashboard for product line profitability and margin performance analysis. Transforms 10,000+ transaction records into actionable intelligence for pricing, portfolio optimization, and strategic decision-making.

## ✨ Features

### 📊 **11 Analytical Tabs**
| Tab | Purpose |
|-----|---------|
| **Product Profitability** | Margin leaderboard, profit contribution, product performance cards |
| **Division Performance** | Revenue vs profit comparison, margin distributions, efficiency matrix |
| **Cost & Margin Diagnostics** | Cost-sales scatter, risk distribution, pricing efficiency analysis |
| **🧮 What-If Simulator** | Price/cost/volume impact modeling with sensitivity analysis |
| **🎯 SKU Scorecard** | Portfolio rationalization engine (KEEP/OPTIMIZE/KILL) |
| **Profit Concentration** | Pareto curves, dependency risk, regional distribution |
| **Temporal Trends** | Monthly/quarterly trends, seasonal margin patterns |
| **Factory Analysis** | Geographic map, factory performance, product-by-factory detail |
| **📦 Inventory & Supply Chain** | Days of supply, turnover rates, stock status classification |
| **📋 Budget vs Actual** | Variance analysis, profit bridge waterfall charts |
| **🚨 Alerts & Monitoring** | Configurable thresholds, email/Slack webhooks, alert history |

### 🎨 **UI/UX Excellence**
- **Dark/Light theme** with CSS variable system
- **Glassmorphism** cards with backdrop blur effects
- **Staggered animations** and hover micro-interactions
- **Responsive design** (mobile breakpoints at 1200px/768px)
- **Critical alert banners** with pulse animation for at-risk SKUs

### 📤 **Export & Sharing**
- **PDF Executive Report** (3-page: summary, top products, division performance)
- **CSV Downloads** (product metrics, division metrics)
- **Period Comparison** mode (current vs prior period with delta badges)
- **Alert Configuration** (margin threshold, concentration, email/Slack)

## 🚀 Quick Start

### Local Development
```bash
# Clone repository
git clone https://github.com/yourusername/nassau-candy-profitability.git
cd nassau-candy-profitability

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run dashboard
streamlit run dashboard.py
```

Open http://localhost:8501

### Data Requirements
Place `Nassau Candy Distributor.csv` in the project root, or the app will use pre-computed metrics from:
- `cleaned_data.csv`
- `product_metrics.csv`
- `division_metrics.csv`
- `pareto_metrics.csv`
- `cost_diagnostics.csv`
- `region_metrics.csv` / `state_metrics.csv`
- `monthly_metrics.csv` / `quarterly_metrics.csv`

Run `python analysis.py` to regenerate metrics from raw data.

## 📁 Project Structure

```
nassau-candy-profitability/
├── dashboard.py              # Main Streamlit application (2,900+ lines)
├── analysis.py               # Data cleaning & metric computation
├── requirements.txt          # Python dependencies
├── .gitignore               # Git ignore rules
├── README.md                # This file
├── RESEARCH_PAPER.md        # Full analytical research paper
├── EXECUTIVE_SUMMARY.md     # Stakeholder-facing summary
├── Nassau Candy Distributor.csv  # Raw data (10,194 records)
└── *.csv                    # Pre-computed metric files
```

## 📈 Key Findings

| Metric | Value | Insight |
|--------|-------|---------|
| **Overall Margin** | 61.8% | Above industry average (45-55%) |
| **Concentration Risk** | **HIGH** | 26.7% SKUs → 80% revenue/profit |
| **Critical Risk SKU** | Kazookles | -$0.75/unit, 7.7% margin |
| **Best Division** | Chocolate | 67.5% avg margin |
| **Best Factory** | Secret Factory (IA) | 79.7% avg margin |
| **Worst Region** | Interior | 52.6% margin (11pp gap) |

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | Streamlit + Custom CSS (Inter font, CSS variables) |
| **Visualization** | Plotly (interactive charts, maps, waterfall) |
| **Data** | Pandas, NumPy |
| **Export** | fpdf2 (PDF), base64 (CSV download links) |
| **Deployment** | Streamlit Community Cloud / Render / Railway |

## 🌐 Free Deployment Options

### 1. Streamlit Community Cloud (Recommended)
1. Push to GitHub
2. Visit [share.streamlit.io](https://share.streamlit.io)
3. Connect repo → Deploy
3. **Free forever**, auto-sleep after 7 days inactivity

### 2. Render.com
```yaml
# render.yaml
services:
  - type: web
    name: nassau-candy
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: streamlit run dashboard.py --server.port $PORT --server.headless true
```
- Free tier: 750 hrs/month, spins down after 15 min inactivity

### 3. Railway.app
- Connect GitHub → Auto-detects Python → Deploys
- $5/month credit covers hobby usage

### 4. Heroku (No longer free)
- Use only if you have existing dyno credits

## 🔧 Configuration

### Environment Variables (Optional)
```bash
# .streamlit/secrets.toml
ALERT_EMAIL_RECIPIENTS = "analyst@company.com"
ALERT_SLACK_WEBHOOK = "https://hooks.slack.com/services/..."
```

### Alert Thresholds (Sidebar)
- **Margin Alert**: Default 20% (triggers on Kazookles at 7.7%)
- **Concentration Alert**: Default 80% (triggers at 26.7%)
- **Channels**: Email, Slack webhook

## 📚 Documentation

- **[Research Paper](RESEARCH_PAPER.md)** - Full methodology, results, discussion, recommendations
- **[Executive Summary](EXECUTIVE_SUMMARY.md)** - Stakeholder-ready with governance framework
- **Code Comments** - Inline documentation in `dashboard.py` and `analysis.py`

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- **Data**: Nassau Candy Distributor transaction records
- **Framework**: Streamlit, Plotly, Pandas communities
- **Icons**: Unicode emoji / custom CSS
- **Inspiration**: Modern BI dashboard patterns

---

**Built with ❤️ for data-driven confectionery decisions**

[⬆ Back to Top](#-nassau-candy-distributor---product-line-profitability-analysis)