import os
import sys
import yaml
import pickle
from pathlib import Path
from typing import Any
from src.logger import logger
from src.exception import CustomException

def read_yaml(path_to_yaml: Path) -> dict:
    """Reads a YAML file and returns its content as a dict."""
    try:
        with open(path_to_yaml, "r") as yaml_file:
            content = yaml.safe_load(yaml_file)
            logger.info(f"YAML file: {path_to_yaml} loaded successfully.")
            return content
    except Exception as e:
        raise CustomException(e, sys)

def create_directories(path_to_directories: list, verbose=True):
    """Creates a list of directories if they don't exist."""
    try:
        for path in path_to_directories:
            os.makedirs(path, exist_ok=True)
            if verbose:
                logger.info(f"Created directory at: {path}")
    except Exception as e:
        raise CustomException(e, sys)

def save_bin(data: Any, path: Path):
    """Saves data as a binary (pickle) file."""
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump(data, f)
        logger.info(f"Binary file saved successfully at: {path}")
    except Exception as e:
        raise CustomException(e, sys)

def load_bin(path: Path) -> Any:
    """Loads binary (pickle) file data."""
    try:
        with open(path, "rb") as f:
            data = pickle.load(f)
        logger.info(f"Binary file loaded successfully from: {path}")
        return data
    except Exception as e:
        raise CustomException(e, sys)
