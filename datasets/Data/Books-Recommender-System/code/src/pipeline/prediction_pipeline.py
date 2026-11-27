import sys
import numpy as np
import pandas as pd
from pathlib import Path
from src.config.configuration import AppConfiguration
from src.utils.common import load_bin
from src.logger import logger
from src.exception import CustomException

class RecommendationEngine:
    def __init__(self):
        try:
            config_mgr = AppConfiguration()
            rec_config = config_mgr.get_model_recommendation_config()

            self.model = load_bin(rec_config.model_path)
            self.book_pivot = load_bin(rec_config.book_pivot_path)
            self.final_rating = load_bin(rec_config.final_rating_path)
            logger.info("Recommendation Engine initialized and serialized objects loaded.")
        except Exception as e:
            raise CustomException(e, sys)

    def recommend(self, book_name: str):
        """Given a book title, finds top 5 nearest neighbor recommendations along with poster URLs."""
        try:
            if book_name not in self.book_pivot.index:
                logger.warning(f"Book title '{book_name}' not found in pivot table index.")
                return [], []

            # Locate row index of book_name
            book_id = np.where(self.book_pivot.index == book_name)[0][0]

            # Find 6 nearest neighbors (1st neighbor is the query book itself)
            distances, suggestions = self.model.kneighbors(
                self.book_pivot.iloc[book_id, :].values.reshape(1, -1),
                n_neighbors=6
            )

            recommended_books = []
            poster_urls = []

            default_poster = "https://images.amazon.com/images/P/059035342X.01.MZZZZZZZ.jpg"

            for i in range(len(suggestions[0])):
                idx = suggestions[0][i]
                title = self.book_pivot.index[idx]
                
                # Skip the input query book itself
                if title == book_name and i == 0:
                    continue

                recommended_books.append(title)

                # Fetch image URL from final_rating dataset
                matching_items = self.final_rating[self.final_rating['title'] == title]
                if not matching_items.empty and 'image_url' in matching_items.columns:
                    url = matching_items.iloc[0]['image_url']
                    poster_urls.append(url if isinstance(url, str) and url.startswith("http") else default_poster)
                else:
                    poster_urls.append(default_poster)

            return recommended_books[:5], poster_urls[:5]

        except Exception as e:
            raise CustomException(e, sys)
