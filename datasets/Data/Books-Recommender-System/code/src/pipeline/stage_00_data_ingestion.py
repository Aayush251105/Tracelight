import sys
from src.config.configuration import AppConfiguration
from src.components.data_ingestion import DataIngestion
from src.logger import logger
from src.exception import CustomException

STAGE_NAME = "Stage 0: Data Ingestion"

class DataIngestionPipeline:
    def __init__(self):
        pass

    def main(self):
        config_mgr = AppConfiguration()
        data_ingestion_config = config_mgr.get_data_ingestion_config()
        data_ingestion = DataIngestion(config=data_ingestion_config)
        data_ingestion.download_file()
        data_ingestion.extract_zip_file()

if __name__ == '__main__':
    try:
        logger.info(f">>>>>> {STAGE_NAME} started <<<<<<")
        obj = DataIngestionPipeline()
        obj.main()
        logger.info(f">>>>>> {STAGE_NAME} completed <<<<<<\n\nx==========x")
    except Exception as e:
        logger.exception(e)
        raise CustomException(e, sys)
