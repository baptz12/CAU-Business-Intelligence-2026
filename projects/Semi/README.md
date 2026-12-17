# Semi

Business Intelligence — Fall 2026 · Chung-Ang University

## Project overview

**GlobalStream: Cross-Country Streaming Analytics & Cultural Intelligence**

When video streaming platforms expand abroad, they face a severe cross-border cold-start problem: licensing foreign catalogs costs millions, yet platforms lack local watch history to make relevant recommendations. Furthermore, cultural preferences vary greatly across borders, causing domestic hits to frequently flop overseas.

GlobalStream is an executive Business Intelligence decision-support workbench that analyzes international viewing patterns to assist two core decisions:
1. **Catalog Licensing & Syndication:** Identifying culturally compatible markets (e.g., France and Switzerland) to syndicate regional catalog rights safely.
2. **Content Export Strategy:** Tracking cross-border title velocity to prioritize marketing spend for local shows with global breakout potential.

### Methodology & Core Results
- **Two-Tier Data Strategy:** Combines official Netflix weekly Top 10 viewership data across 90+ countries with an empirical field survey of international students (France, Denmark, Korea, China).
- **National Profiles:** Shows a clear format divide—East Asian markets dedicate over 65% of top charts to serialized TV shows, whereas European markets exhibit faster film rotation.
- **Bilateral Jaccard Similarity:** Uses set overlap over historical Top 10 rankings to quantify cultural catalog compatibility between country pairs.
- **Audience Ground Truth:** Reveals that over 75% of viewers discover foreign content via social media buzz (TikTok, Instagram) and friends rather than default platform carousels, with a strong European preference for original audio with subtitles.

---

## Code and reproducibility

### Prerequisites
- Python 3.10+
- Dependencies listed in `requirements.txt` (`pandas`, `plotly`, `streamlit`, `networkx`, `scikit-learn`)

### Running the Project
```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate       # On Windows: .\venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Re-process data pipelines
python src/data_processing.py
python src/analysis.py

# 4. Launch the interactive dashboard
streamlit run app.py