from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd
import numpy as np

class ContentRecommender:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english')
        self.similarity_matrix = None
        self.indices = None
        self.df = None

    def _create_soup(self, row):
        """Combine relevant features into a single text representation."""
        director = str(row['director']).replace('Unknown Director', '')
        cast = str(row['cast']).replace('Unknown Cast', '')
        country = str(row['country']).replace('Unknown Country', '')
        listed_in = str(row['listed_in'])
        rating = str(row['rating'])
        desc = str(row['description'])
        
        soup = f"{row['title']} {director} {cast} {country} {listed_in} {rating} {desc}"
        return soup.lower()

    def fit(self, df):
        """Fit the vectorizer and compute cosine similarity matrix."""
        self.df = df.reset_index(drop=True)
        soup_series = self.df.apply(self._create_soup, axis=1)
        
        tfidf_matrix = self.vectorizer.fit_transform(soup_series)
        self.similarity_matrix = cosine_similarity(tfidf_matrix, tfidf_matrix)
        self.indices = pd.Series(self.df.index, index=self.df['title'].str.lower()).drop_duplicates()

    def get_recommendations(self, title, top_n=5):
        """Get top N recommendations for a given title."""
        if self.similarity_matrix is None or self.df is None:
            raise ValueError("Recommender model has not been fitted yet.")
            
        clean_title = title.strip().lower()
        
        if clean_title not in self.indices:
            # Fallback search by substring
            matches = [t for t in self.indices.index if clean_title in t]
            if not matches:
                return []
            clean_title = matches[0]
            
        idx = self.indices[clean_title]
        if isinstance(idx, pd.Series):
            idx = idx.iloc[0]
            
        sim_scores = list(enumerate(self.similarity_matrix[idx]))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        
        # Exclude the query movie itself (index 0)
        sim_scores = sim_scores[1:top_n+1]
        
        recommendations = []
        for i, score in sim_scores:
            item = self.df.iloc[i].to_dict()
            item['match_score'] = round(float(score) * 100, 1)
            recommendations.append(item)
            
        return recommendations
