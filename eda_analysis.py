import sys
import os
from src.data_processor import load_data, get_kpis, get_exploded_series
from src.recommender import ContentRecommender

def run_eda():
    print("=" * 60)
    print("        NETFLIX MOVIES & TV SHOWS - EXPLORATORY DATA ANALYSIS      ")
    print("=" * 60)
    
    data_path = "data/netflix_titles.csv"
    if not os.path.exists(data_path):
        print(f"Error: Dataset not found at {data_path}. Please run generate_dataset.py first.")
        return
        
    df = load_data(data_path)
    kpis = get_kpis(df)
    
    print(f"\n[+] KEY METRICS SUMMARY:")
    print(f"    - Total Netflix Titles:   {kpis['total_titles']}")
    print(f"    - Movies Count:           {kpis['movies_count']} ({kpis['movie_pct']}%)")
    print(f"    - TV Shows Count:         {kpis['tv_count']} ({kpis['tv_pct']}%)")
    print(f"    - Avg Movie Duration:     {kpis['avg_duration']} minutes")
    print(f"    - Top Content Genre:      {kpis['top_genre']}")
    print(f"    - Top Content Country:    {kpis['top_country']}")
    
    print("\n[+] CONTENT RATING DISTRIBUTION:")
    rating_counts = df['rating'].value_counts()
    for rating, count in rating_counts.items():
        pct = round(count / len(df) * 100, 1)
        print(f"    - {rating:<8}: {count:>4} titles ({pct}%)")
        
    print("\n[+] TOP 5 GENRES:")
    genres_series = get_exploded_series(df, 'listed_in')
    for genre, count in genres_series.value_counts().head(5).items():
        print(f"    - {genre:<25}: {count} titles")
        
    print("\n[+] TOP 5 PRODUCING COUNTRIES:")
    country_series = get_exploded_series(df, 'country')
    country_series = country_series[country_series != 'Unknown Country']
    for country, count in country_series.value_counts().head(5).items():
        print(f"    - {country:<20}: {count} titles")

    print("\n[+] TESTING AI RECOMMENDATION ENGINE:")
    recommender = ContentRecommender()
    recommender.fit(df)
    
    sample_title = df['title'].iloc[0]
    recs = recommender.get_recommendations(sample_title, top_n=3)
    
    print(f"    Query Title: '{sample_title}' ({df['type'].iloc[0]})")
    print(f"    Top Recommendations:")
    for idx, rec in enumerate(recs, 1):
        print(f"      {idx}. {rec['title']} ({rec['type']} - {rec['release_year']}) | Match: {rec['match_score']}%")
        print(f"         Genres: {rec['listed_in']}")
        print(f"         Plot: {rec['description'][:90]}...")
        
    print("\n" + "=" * 60)
    print("EDA Execution Completed Successfully!")
    print("=" * 60)

if __name__ == "__main__":
    run_eda()
