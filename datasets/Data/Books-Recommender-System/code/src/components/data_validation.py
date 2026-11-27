import os
import sys
import pandas as pd
from pathlib import Path
from src.logger import logger
from src.exception import CustomException
from src.utils.common import save_bin
from src.entity.config_entity import DataValidationConfig

class DataValidation:
    def __init__(self, config: DataValidationConfig):
        self.config = config

    def validate_and_clean_data(self):
        """Loads raw CSVs, filters by user and book rating thresholds, merges datasets, and serializes clean data."""
        try:
            logger.info("Starting Data Validation and Cleaning component...")
            
            # Helper to read CSV with dynamic separator handling
            def read_csv_flex(filepath):
                try:
                    df = pd.read_csv(filepath, sep=';', encoding='latin-1', on_bad_lines='skip', low_memory=False)
                    if len(df.columns) <= 1:
                        df = pd.read_csv(filepath, sep=',', encoding='utf-8', on_bad_lines='skip', low_memory=False)
                    return df
                except Exception:
                    return pd.read_csv(filepath, on_bad_lines='skip', low_memory=False)

            books = read_csv_flex(self.config.books_csv)
            ratings = read_csv_flex(self.config.ratings_csv)

            logger.info(f"Loaded books dataset shape: {books.shape}, ratings dataset shape: {ratings.shape}")

            # Standardize column names
            books_cols = {c: c.replace(' ', '_').replace('-', '_') for c in books.columns}
            ratings_cols = {c: c.replace(' ', '_').replace('-', '_') for c in ratings.columns}
            books.rename(columns=books_cols, inplace=True)
            ratings.rename(columns=ratings_cols, inplace=True)

            title_col = 'Book_Title' if 'Book_Title' in books.columns else 'title'
            user_col = 'User_ID' if 'User_ID' in ratings.columns else 'user_id'
            rating_col = 'Book_Rating' if 'Book_Rating' in ratings.columns else 'rating'
            image_col = 'Image_URL_M' if 'Image_URL_M' in books.columns else ('Image_URL_L' if 'Image_URL_L' in books.columns else 'image_url')

            # Keep necessary columns
            books = books[['ISBN', title_col, 'Book_Author', image_col] if 'Book_Author' in books.columns else ['ISBN', title_col, image_col]]
            books.rename(columns={title_col: 'title', image_col: 'image_url'}, inplace=True)

            ratings.rename(columns={user_col: 'user_id', rating_col: 'rating'}, inplace=True)

            # Merge books and ratings
            ratings_with_name = ratings.merge(books, on='ISBN')

            # Filter 1: Active Users (users with ratings count >= min_user_ratings)
            user_rating_counts = ratings_with_name.groupby('user_id').count()['rating']
            min_users = self.config.min_user_ratings
            active_users = user_rating_counts[user_rating_counts >= min_users].index
            
            # If threshold yields too few rows (e.g. sample data), adjust threshold adaptively
            filtered_by_user = ratings_with_name[ratings_with_name['user_id'].isin(active_users)]
            if len(filtered_by_user) < 50:
                logger.info("Adaptive filtering: adjusting user rating threshold for sample dataset.")
                active_users = user_rating_counts[user_rating_counts >= 5].index
                filtered_by_user = ratings_with_name[ratings_with_name['user_id'].isin(active_users)]

            # Filter 2: Frequently Rated Books (books with ratings count >= min_book_ratings)
            book_rating_counts = filtered_by_user.groupby('title').count()['rating']
            min_books = self.config.min_book_ratings
            famous_books = book_rating_counts[book_rating_counts >= min_books].index

            if len(famous_books) < 5:
                logger.info("Adaptive filtering: adjusting book rating threshold for sample dataset.")
                famous_books = book_rating_counts[book_rating_counts >= 2].index

            final_rating = filtered_by_user[filtered_by_user['title'].isin(famous_books)]
            final_rating = final_rating.drop_duplicates(subset=['user_id', 'title'])

            logger.info(f"Final cleaned ratings dataset shape: {final_rating.shape}")

            # Save clean CSV and serialized final_rating.pkl
            os.makedirs(os.path.dirname(self.config.clean_data_path), exist_ok=True)
            final_rating.to_csv(self.config.clean_data_path, index=False)

            save_bin(final_rating, self.config.final_rating_path)
            logger.info(f"Cleaned ratings serialized to {self.config.final_rating_path}")

        except Exception as e:
            raise CustomException(e, sys)
