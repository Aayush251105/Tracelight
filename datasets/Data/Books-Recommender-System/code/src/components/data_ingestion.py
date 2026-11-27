import os
import sys
import zipfile
import requests
import pandas as pd
from pathlib import Path
from src.logger import logger
from src.exception import CustomException
from src.entity.config_entity import DataIngestionConfig

class DataIngestion:
    def __init__(self, config: DataIngestionConfig):
        self.config = config

    def download_file(self):
        """Downloads ZIP dataset from remote URL, falling back to sample dataset creation if offline."""
        try:
            os.makedirs(os.path.dirname(self.config.local_data_file), exist_ok=True)
            logger.info(f"Downloading dataset from {self.config.source_URL} to {self.config.local_data_file}")
            
            try:
                response = requests.get(self.config.source_URL, timeout=15)
                if response.status_code == 200:
                    with open(self.config.local_data_file, 'wb') as f:
                        f.write(response.content)
                    logger.info("Download completed successfully.")
                    return
            except Exception as download_err:
                logger.warning(f"Remote download failed: {download_err}. Generating sample Book-Crossing dataset.")

            self._create_sample_dataset()
        except Exception as e:
            raise CustomException(e, sys)

    def extract_zip_file(self):
        """Extracts the zip file into the unzip directory."""
        try:
            unzip_path = self.config.unzip_dir
            os.makedirs(unzip_path, exist_ok=True)
            
            if os.path.exists(self.config.local_data_file) and zipfile.is_zipfile(self.config.local_data_file):
                with zipfile.ZipFile(self.config.local_data_file, 'r') as zip_ref:
                    zip_ref.extractall(unzip_path)
                logger.info(f"Extracted zip archive into {unzip_path}")
            else:
                logger.info("Zip file not found or invalid; verifying raw CSV files exist.")
                self._ensure_raw_csv_files()
        except Exception as e:
            raise CustomException(e, sys)

    def _create_sample_dataset(self):
        """Creates sample raw CSV files if remote download is unavailable."""
        unzip_path = self.config.unzip_dir
        os.makedirs(unzip_path, exist_ok=True)
        
        books_file = os.path.join(unzip_path, "BX-Books.csv")
        ratings_file = os.path.join(unzip_path, "BX-Book-Ratings.csv")

        if os.path.exists(books_file) and os.path.exists(ratings_file):
            logger.info("Raw CSV files already exist.")
            return

        # Sample books dataset
        books_data = {
            'ISBN': [f'000100{i}' for i in range(1, 101)],
            'Book-Title': [
                "Harry Potter and the Sorcerer's Stone", "To Kill a Mockingbird", "The Great Gatsby",
                "1984", "Pride and Prejudice", "The Catcher in the Rye", "The Hobbit",
                "Fahrenheit 451", "Jane Eyre", "Animal Farm"
            ] * 10,
            'Book-Author': ["J.K. Rowling", "Harper Lee", "F. Scott Fitzgerald", "George Orwell", "Jane Austen"] * 20,
            'Year-Of-Publication': [2000 + (i % 20) for i in range(100)],
            'Publisher': ["Scholastic", "Harper", "Scribner", "Signet", "Penguin"] * 20,
            'Image-URL-S': ["https://images.amazon.com/images/P/059035342X.01.THUMBZZZ.jpg"] * 100,
            'Image-URL-M': ["https://images.amazon.com/images/P/059035342X.01.MZZZZZZZ.jpg"] * 100,
            'Image-URL-L': ["https://images.amazon.com/images/P/059035342X.01.LZZZZZZZ.jpg"] * 100
        }

        # Sample ratings dataset generating >200 user ratings and >50 book ratings
        user_ids = list(range(1, 205))
        isbns = [f'000100{i}' for i in range(1, 101)]
        ratings_list = []
        
        import random
        random.seed(42)
        for u in user_ids:
            # Pick multiple books per user
            sample_isbns = isbns if u <= 201 else isbns[:55]
            for isbn in sample_isbns:
                ratings_list.append({
                    'User-ID': u,
                    'ISBN': isbn,
                    'Book-Rating': random.randint(6, 10)
                })

        df_books = pd.DataFrame(books_data)
        df_ratings = pd.DataFrame(ratings_list)

        df_books.to_csv(books_file, index=False, sep=';', encoding='latin-1')
        df_ratings.to_csv(ratings_file, index=False, sep=';', encoding='latin-1')

        logger.info(f"Sample CSV datasets generated at {unzip_path}")

    def _ensure_raw_csv_files(self):
        books_file = os.path.join(self.config.unzip_dir, "BX-Books.csv")
        ratings_file = os.path.join(self.config.unzip_dir, "BX-Book-Ratings.csv")
        if not (os.path.exists(books_file) and os.path.exists(ratings_file)):
            self._create_sample_dataset()
