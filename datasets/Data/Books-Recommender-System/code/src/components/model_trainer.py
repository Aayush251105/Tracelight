import os
import sys
from scipy.sparse import csr_matrix
from sklearn.neighbors import NearestNeighbors
from src.logger import logger
from src.exception import CustomException
from src.utils.common import load_bin, save_bin
from src.entity.config_entity import ModelTrainerConfig

class ModelTrainer:
    def __init__(self, config: ModelTrainerConfig):
        self.config = config

    def initiate_model_training(self):
        """Converts pivot matrix to sparse CSR format, fits NearestNeighbors KNN estimator, and serializes model.pkl."""
        try:
            logger.info("Starting Model Trainer component...")
            book_pivot = load_bin(self.config.book_pivot_path)

            logger.info(f"Loaded book_pivot matrix of shape {book_pivot.shape}")

            # Convert to CSR sparse matrix
            book_sparse = csr_matrix(book_pivot.values)

            # Fit NearestNeighbors algorithm
            model = NearestNeighbors(
                algorithm=self.config.algorithm,
                metric=self.config.metric
            )
            model.fit(book_sparse)
            logger.info(f"Fitted NearestNeighbors model with algorithm='{self.config.algorithm}' and metric='{self.config.metric}'")

            # Save model artifact
            save_bin(model, self.config.model_path)
            logger.info(f"Saved trained KNN model to {self.config.model_path}")

        except Exception as e:
            raise CustomException(e, sys)
