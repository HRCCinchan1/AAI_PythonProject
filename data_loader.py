"""
Module: data_loader.py
Project: Flight Delay and Airline Carrier Performance Analyzer
Course: AAI 551
Authors: Cinchan Harikrishna, Ryan Grigoletto
Description: This file streams flight delay CSV files in chunks using a generator,
validates file existence and required columns, coerces numeric columns,
and drops rows missing an airline identifier.
"""

from pathlib import Path
import pandas as pd

# Tuple (immutable) of 12 monthly zip archive paths under data/raw/
DATA_FILES: tuple[Path, ...] = tuple(
    Path(f"data/raw/2025_{month:02d}.zip") for month in range(1, 13)
)

# List (mutable) of numeric columns to clean across chunks
NUMERIC_COLUMNS: list[str] = [
    "DEP_DELAY",
    "ARR_DELAY",
    "DISTANCE",
    "AIR_TIME",
]

AIRLINE_COL: str = "OP_UNIQUE_CARRIER"
CHUNK_SIZE: int = 100_000

def verify_file_exists(file_path: Path) -> None:
    """
    Checks that the given path points to an existing file before any reading or decompression begins.
    
    Input:
        file_path (Path): Path to a zip archive on disk.

    Output:
        Raises FileNotFoundError if the file does not exist.
        
    """
    path_obj = Path(file_path)
    if not path_obj.is_file():
        raise FileNotFoundError(
            f"Required data file not found: '{path_obj}'. "
            "Check that 'data/raw/2025_XX.zip' exists and matches your working directory."
        )