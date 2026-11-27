import sys
from src.pipeline.stage_00_data_ingestion import DataIngestionPipeline
from src.pipeline.stage_01_data_validation import DataValidationPipeline
from src.pipeline.stage_02_data_transformation import DataTransformationPipeline
from src.pipeline.stage_03_model_trainer import ModelTrainerPipeline
from src.logger import logger
from src.exception import CustomException

class TrainingPipeline:
    def run_pipeline(self):
        try:
            logger.info("Starting End-to-End Books Recommender System Training Pipeline...")
            
            logger.info("Executing Stage 0: Data Ingestion...")
            stage0 = DataIngestionPipeline()
            stage0.main()

            logger.info("Executing Stage 1: Data Validation...")
            stage1 = DataValidationPipeline()
            stage1.main()

            logger.info("Executing Stage 2: Data Transformation...")
            stage2 = DataTransformationPipeline()
            stage2.main()

            logger.info("Executing Stage 3: Model Trainer...")
            stage3 = ModelTrainerPipeline()
            stage3.main()

            logger.info("End-to-End Training Pipeline executed successfully!")
        except Exception as e:
            logger.exception(e)
            raise CustomException(e, sys)

if __name__ == '__main__':
    pipeline = TrainingPipeline()
    pipeline.run_pipeline()
