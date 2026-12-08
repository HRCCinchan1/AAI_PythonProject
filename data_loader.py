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

def clean_chunk(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean a single flight DataFrame chunk.

    Validates that required columns exist, coerces numeric delay/flight fields
    into numeric types (turning invalid strings into NaN), and removes rows
    missing an airline code.
    """
    required_cols = [AIRLINE_COL, *NUMERIC_COLUMNS]
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        raise ValueError(
            f"Chunk is missing required column(s): {', '.join(missing_cols)}"
        )

    cleaned = df.copy()

    # Coerce invalid values (e.g., stray text) to NaN rather than failing mid-stream.
    # Legitimate blanks in delay/air-time columns (such as cancelled or diverted flights)
    # also stay as NaN so downstream analysis can handle them intentionally.
    for col in NUMERIC_COLUMNS:
        cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")

    # A flight record without an airline code cannot be attributed to a carrier
    if AIRLINE_COL in cleaned.columns:
        cleaned = cleaned.dropna(subset=[AIRLINE_COL])

    return cleaned

def stream_flight_chunks(file_paths: tuple[Path, ...] = DATA_FILESchunk_size: int = CHUNK_SIZE,
):
    """
    Generator that yields cleaned DataFrame chunks across multiple zip files.
    """
    for file_path in file_paths:
        verify_file_exists(file_path)

        try:
            reader = pd.read_csv(
                file_path,
                compression="zip",
                chunksize=chunk_size,
                low_memory=False,
            )
            for raw_chunk in reader:
                yield clean_chunk(raw_chunk)
        except Exception as exc:
            raise RuntimeError(
                f"Failed while reading or cleaning '{file_path}': {exc}"
            ) from exc

if __name__ == "__main__":
    gen = stream_flight_chunks()
    first_chunk = next(gen)
    print("First chunk shape:", first_chunk.shape)
    print(first_chunk.head())