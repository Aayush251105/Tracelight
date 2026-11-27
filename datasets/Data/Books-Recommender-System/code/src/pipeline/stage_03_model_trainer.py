import sys
from src.config.configuration import AppConfiguration
from src.components.model_trainer import ModelTrainer
from src.logger import logger
from src.exception import CustomException

STAGE_NAME = "Stage 3: Model Trainer"

class ModelTrainerPipeline:
    def __init__(self):
        pass

    def main(self):
        config_mgr = AppConfiguration()
        model_trainer_config = config_mgr.get_model_trainer_config()
        model_trainer = ModelTrainer(config=model_trainer_config)
        model_trainer.initiate_model_training()

if __name__ == '__main__':
    try:
        logger.info(f">>>>>> {STAGE_NAME} started <<<<<<")
        obj = ModelTrainerPipeline()
        obj.main()
        logger.info(f">>>>>> {STAGE_NAME} completed <<<<<<\n\nx==========x")
    except Exception as e:
        logger.exception(e)
        raise CustomException(e, sys)
