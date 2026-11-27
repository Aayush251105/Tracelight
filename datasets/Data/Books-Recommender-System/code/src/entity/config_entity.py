from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class DataIngestionConfig:
    root_dir: Path
    source_URL: str
    local_data_file: Path
    unzip_dir: Path

@dataclass(frozen=True)
class DataValidationConfig:
    root_dir: Path
    books_csv: Path
    ratings_csv: Path
    clean_data_path: Path
    final_rating_path: Path
    min_user_ratings: int
    min_book_ratings: int

@dataclass(frozen=True)
class DataTransformationConfig:
    root_dir: Path
    final_rating_path: Path
    book_pivot_path: Path
    book_names_path: Path
    template_book_names_path: Path

@dataclass(frozen=True)
class ModelTrainerConfig:
    root_dir: Path
    book_pivot_path: Path
    model_path: Path
    algorithm: str
    metric: str
    n_neighbors: int

@dataclass(frozen=True)
class ModelRecommendationConfig:
    model_path: Path
    book_pivot_path: Path
    final_rating_path: Path
