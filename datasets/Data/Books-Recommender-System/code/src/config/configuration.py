from pathlib import Path
from src.utils.common import read_yaml, create_directories
from src.entity.config_entity import (
    DataIngestionConfig,
    DataValidationConfig,
    DataTransformationConfig,
    ModelTrainerConfig,
    ModelRecommendationConfig
)

CONFIG_FILE_PATH = Path("config/config.yaml")

class AppConfiguration:
    def __init__(self, config_filepath=CONFIG_FILE_PATH):
        self.config = read_yaml(config_filepath)
        create_directories([Path(self.config['artifacts_root'])])

    def get_data_ingestion_config(self) -> DataIngestionConfig:
        config = self.config['data_ingestion']
        create_directories([Path(config['root_dir']), Path(config['unzip_dir'])])

        return DataIngestionConfig(
            root_dir=Path(config['root_dir']),
            source_URL=config['source_URL'],
            local_data_file=Path(config['local_data_file']),
            unzip_dir=Path(config['unzip_dir'])
        )

    def get_data_validation_config(self) -> DataValidationConfig:
        config = self.config['data_validation']
        create_directories([Path(config['root_dir']), Path("artifacts/serialized_objects")])

        return DataValidationConfig(
            root_dir=Path(config['root_dir']),
            books_csv=Path(config['books_csv']),
            ratings_csv=Path(config['ratings_csv']),
            clean_data_path=Path(config['clean_data_path']),
            final_rating_path=Path(config['final_rating_path']),
            min_user_ratings=int(config['min_user_ratings']),
            min_book_ratings=int(config['min_book_ratings'])
        )

    def get_data_transformation_config(self) -> DataTransformationConfig:
        config = self.config['data_transformation']
        create_directories([Path(config['root_dir']), Path("templates")])

        return DataTransformationConfig(
            root_dir=Path(config['root_dir']),
            final_rating_path=Path(config['final_rating_path']),
            book_pivot_path=Path(config['book_pivot_path']),
            book_names_path=Path(config['book_names_path']),
            template_book_names_path=Path(config['template_book_names_path'])
        )

    def get_model_trainer_config(self) -> ModelTrainerConfig:
        config = self.config['model_trainer']
        create_directories([Path(config['root_dir'])])

        return ModelTrainerConfig(
            root_dir=Path(config['root_dir']),
            book_pivot_path=Path(config['book_pivot_path']),
            model_path=Path(config['model_path']),
            algorithm=config['algorithm'],
            metric=config['metric'],
            n_neighbors=int(config['n_neighbors'])
        )

    def get_model_recommendation_config(self) -> ModelRecommendationConfig:
        return ModelRecommendationConfig(
            model_path=Path(self.config['model_trainer']['model_path']),
            book_pivot_path=Path(self.config['data_transformation']['book_pivot_path']),
            final_rating_path=Path(self.config['data_validation']['final_rating_path'])
        )
