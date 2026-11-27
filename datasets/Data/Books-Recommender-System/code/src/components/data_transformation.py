import os
import sys
import shutil
import pandas as pd
from pathlib import Path
from src.logger import logger
from src.exception import CustomException
from src.utils.common import load_bin, save_bin
from src.entity.config_entity import DataTransformationConfig

class DataTransformation:
    def __init__(self, config: DataTransformationConfig):
        self.config = config

    def initiate_data_transformation(self):
        """Constructs pivot table (title x user_id), replaces NaN with 0, and serializes pivot matrix and book titles list."""
        try:
            logger.info("Starting Data Transformation component...")
            final_rating = load_bin(self.config.final_rating_path)

            logger.info(f"Loaded final_rating for pivot table creation with {len(final_rating)} rows.")

            # Create pivot table: rows=title, columns=user_id, values=rating
            book_pivot = final_rating.pivot_table(index='title', columns='user_id', values='rating')
            book_pivot.fillna(0, inplace=True)

            book_names = list(book_pivot.index)
            logger.info(f"Pivot table constructed successfully: {book_pivot.shape} (Unique books: {len(book_names)})")

            # Serialize book_pivot.pkl and book_names.pkl
            save_bin(book_pivot, self.config.book_pivot_path)
            save_bin(book_names, self.config.book_names_path)

            # Copy book_names.pkl to templates directory for UI
            os.makedirs(os.path.dirname(self.config.template_book_names_path), exist_ok=True)
            shutil.copy(self.config.book_names_path, self.config.template_book_names_path)
            logger.info(f"Copied book_names.pkl to template path: {self.config.template_book_names_path}")

        except Exception as e:
            raise CustomException(e, sys)
