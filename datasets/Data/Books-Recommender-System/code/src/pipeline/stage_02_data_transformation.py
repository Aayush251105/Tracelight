import sys
from src.config.configuration import AppConfiguration
from src.components.data_transformation import DataTransformation
from src.logger import logger
from src.exception import CustomException

STAGE_NAME = "Stage 2: Data Transformation"

class DataTransformationPipeline:
    def __init__(self):
        pass

    def main(self):
        config_mgr = AppConfiguration()
        data_transformation_config = config_mgr.get_data_transformation_config()
        data_transformation = DataTransformation(config=data_transformation_config)
        data_transformation.initiate_data_transformation()

if __name__ == '__main__':
    try:
        logger.info(f">>>>>> {STAGE_NAME} started <<<<<<")
        obj = DataTransformationPipeline()
        obj.main()
        logger.info(f">>>>>> {STAGE_NAME} completed <<<<<<\n\nx==========x")
    except Exception as e:
        logger.exception(e)
        raise CustomException(e, sys)
