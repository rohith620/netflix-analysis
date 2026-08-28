import pandas as pd
import numpy as np

def load_data(filepath="data/netflix_titles.csv"):
    """Load raw dataset from CSV file."""
    df = pd.read_csv(filepath)
    return clean_data(df)

def clean_data(df):
    """Clean and preprocess Netflix dataset for analysis."""
    df = df.copy()
    
    # Fill missing text values
    df['director'] = df['director'].fillna('Unknown Director')
    df['cast'] = df['cast'].fillna('Unknown Cast')
    df['country'] = df['country'].fillna('Unknown Country')
    df['rating'] = df['rating'].fillna('UR')
    
    # Parse date_added
    df['date_added'] = df['date_added'].astype(str).str.strip()
    df['date_added_dt'] = pd.to_datetime(df['date_added'], format='%B %d, %Y', errors='coerce')
    df['year_added'] = df['date_added_dt'].dt.year.fillna(df['release_year']).astype(int)
    df['month_added'] = df['date_added_dt'].dt.month_name().fillna('Unknown')
    
    # Extract numerical duration and unit
    def parse_duration(val):
        if pd.isna(val):
            return 0, 'Unknown'
        parts = str(val).split()
        if len(parts) >= 2:
            try:
                num = int(parts[0])
                unit = 'min' if 'min' in parts[1].lower() else 'Seasons'
                return num, unit
            except ValueError:
                return 0, 'Unknown'
        return 0, 'Unknown'
        
    dur_parsed = df['duration'].apply(parse_duration)
    df['duration_num'] = [d[0] for d in dur_parsed]
    df['duration_unit'] = [d[1] for d in dur_parsed]
    
    # First listed genre
    df['primary_genre'] = df['listed_in'].apply(lambda x: [g.strip() for g in str(x).split(',')][0] if pd.notna(x) else 'Unknown')
    
    # First listed country
    df['primary_country'] = df['country'].apply(lambda x: [c.strip() for c in str(x).split(',')][0] if pd.notna(x) else 'Unknown')
    
    return df

def get_kpis(df):
    """Calculate key performance indicators."""
    if df.empty:
        return {
            "total_titles": 0, "movies_count": 0, "tv_count": 0,
            "movie_pct": 0, "tv_pct": 0, "avg_duration": 0,
            "top_genre": "N/A", "top_country": "N/A"
        }
        
    if 'duration_num' not in df.columns:
        df = clean_data(df)

    total_titles = len(df)
    movies_count = len(df[df['type'] == 'Movie'])
    tv_count = len(df[df['type'] == 'TV Show'])
    movie_pct = round((movies_count / total_titles) * 100, 1) if total_titles > 0 else 0
    tv_pct = round((tv_count / total_titles) * 100, 1) if total_titles > 0 else 0
    
    movies_df = df[df['type'] == 'Movie']
    avg_duration = round(movies_df['duration_num'].mean(), 1) if not movies_df.empty and 'duration_num' in movies_df.columns else 0

    
    # Top genre
    genres_series = get_exploded_series(df, 'listed_in')
    top_genre = genres_series.mode()[0] if not genres_series.empty else "N/A"
    
    # Top country
    countries_series = get_exploded_series(df, 'country')
    top_country = countries_series[countries_series != 'Unknown Country'].mode()
    top_country_str = top_country[0] if not top_country.empty else "N/A"
    
    return {
        "total_titles": total_titles,
        "movies_count": movies_count,
        "tv_count": tv_count,
        "movie_pct": movie_pct,
        "tv_pct": tv_pct,
        "avg_duration": avg_duration,
        "top_genre": top_genre,
        "top_country": top_country_str
    }

def get_exploded_series(df, column_name):
    """Explode comma-separated strings into a single Pandas Series."""
    series = df[column_name].dropna().apply(lambda x: [item.strip() for item in str(x).split(',')])
    return series.explode()
