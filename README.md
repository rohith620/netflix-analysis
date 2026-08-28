# 🎬 Netflix Movie & TV Show Analytics Platform

An end-to-end Python Data Science & Machine Learning project analyzing Netflix Movies and TV Shows. Featuring Exploratory Data Analysis (EDA), interactive Plotly visualizations, an AI-powered Content Recommendation Engine (TF-IDF + Cosine Similarity), and a modern Streamlit web dashboard.

---

## 🌟 Key Features

1. **Executive Analytics Dashboard**:
   - Real-time KPI summaries (Total Titles, Movie %, TV Show %, Avg Duration, Top Genre, Top Country).
   - Content Type Distribution (Donut Chart).
   - Multi-year Content Growth Trend (Stacked Area Chart).
   - Interactive Global Production Map (Choropleth).

2. **Deep-Dive Data Insights**:
   - Top 10 Genres & Top Directors visual breakdown.
   - Audience Rating Distribution (TV-MA, PG-13, R, etc.).
   - Movie Duration Distribution Histogram (in minutes).

3. **🤖 Natural Language AI Recommender**:
   - Machine Learning Content Recommendation Engine powered by `scikit-learn`.
   - Uses **TF-IDF Vectorization** and **Cosine Similarity** on titles, plot summaries, genres, directors, cast, and age ratings.
   - Instantly calculates percentage similarity matches for any selected Netflix movie or TV show.

4. **Interactive Search & Data Export**:
   - Live full-text search across titles, directors, actors, and plot descriptions.
   - One-click CSV dataset export of filtered results.

---

## 📂 Project Architecture

```
netflix_analysis/
├── data/
│   └── netflix_titles.csv        # Comprehensive dataset (1200+ entries)
├── src/
│   ├── data_processor.py         # Data cleaning, parsing, KPI metrics computation
│   └── recommender.py            # TF-IDF & Cosine Similarity ML Recommender
├── generate_dataset.py           # Script to generate/populate rich dataset
├── eda_analysis.py               # Command-line EDA & summary statistics script
├── app.py                        # Streamlit web application with Netflix dark UI
├── requirements.txt              # Python package dependencies
└── README.md                     # Project Documentation
```

---

## 🚀 Quick Start Guide

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Generate / Prepare Dataset
```bash
python generate_dataset.py
```

### 3. Run Command-Line Exploratory Data Analysis (EDA)
```bash
python eda_analysis.py
```

### 4. Launch Interactive Web Dashboard
```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501` to explore the dashboard and recommendation engine!

---

## 📊 Summary Findings & Insights

- **Content Ratio**: Movies constitute ~68% of Netflix's overall catalog, while TV Shows account for ~32%.
- **Average Duration**: The average runtime for movies on Netflix is ~105 minutes.
- **Top Producing Regions**: United States, India, United Kingdom, and South Korea dominate overall content production.
- **Audience Targeting**: TV-MA and PG-13 represent the largest share of content ratings on the platform.
