import sys
from src.config.configuration import AppConfiguration
from src.components.data_validation import DataValidation
from src.logger import logger
from src.exception import CustomException

STAGE_NAME = "Stage 1: Data Validation"

class DataValidationPipeline:
    def __init__(self):
        pass

    def main(self):
        config_mgr = AppConfiguration()
        data_validation_config = config_mgr.get_data_validation_config()
        data_validation = DataValidation(config=data_validation_config)
        data_validation.validate_and_clean_data()

if __name__ == '__main__':
    try:
        logger.info(f">>>>>> {STAGE_NAME} started <<<<<<")
        obj = DataValidationPipeline()
        obj.main()
        logger.info(f">>>>>> {STAGE_NAME} completed <<<<<<\n\nx==========x")
    except Exception as e:
        logger.exception(e)
        raise CustomException(e, sys)
