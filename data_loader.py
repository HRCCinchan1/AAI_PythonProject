"""
Module: data_loader.py
Project: Flight Delay and Airline Carrier Performance Analyzer
Course: AAI 551
Authors: Cinchan Harikrishna, Ryan Grigoletto
Description: This file streams flight delay CSV files in chunks using a generator,
validates file existence and required columns, cleans numeric columns,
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
    "CRS_DEP_TIME",
    "DEP_TIME",
    "CRS_ARR_TIME",
    "ARR_TIME",
    "DEP_DELAY",
    "ARR_DELAY",
    "DEP_DEL15",
    "ARR_DEL15",
    "CANCELLED",
    "DIVERTED",
    "DISTANCE",
    "CARRIER_DELAY",
    "WEATHER_DELAY",
    "NAS_DELAY",
    "SECURITY_DELAY",
    "LATE_AIRCRAFT_DELAY",
]

AIRLINE_COL: str = "OP_UNIQUE_CARRIER"
CHUNK_SIZE: int = 100_000


def verify_file_exists(file_path: Path) -> None:
    """
    Purpose:
        Checks that the given path points to an existing file before any
        reading or decompression begins
    
    Input:
        file_path (Path): Path to a zip archive on file

    Output:
        Raises FileNotFoundError if the file does not exist
    """
    path_obj = Path(file_path)
    if not path_obj.is_file():
        raise FileNotFoundError(
            f"Required data file not found: '{path_obj}'. "
            "Check that 'data/raw/2025_XX.zip' exists and matches your working directory."
        )


def clean_chunk(df: pd.DataFrame) -> pd.DataFrame:
    """
    Input:
        df (pd.DataFrame): A single raw DataFrame chunk read from a flight CSV.

    Output:
        pd.DataFrame: A cleaned copy of the chunk with numeric columns coerced
        and rows missing an airline code removed. Raises ValueError if required
        columns are missing.

    Purpose:
        Verifies required columns exist, converts configured numeric columns
        with pd.to_numeric(..., errors="coerce") so invalid values or blank
        fields (such as cancelled flight delays or unset delay causes) become NaN,
        and drops rows missing an airline identifier.
    """
    required_cols = [AIRLINE_COL, *NUMERIC_COLUMNS]
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        raise ValueError(
            f"Chunk is missing required column(s): {', '.join(missing_cols)}"
        )

    cleaned = df.copy()

    # Coerce invalid values (e.g., stray text) to NaN rather than failing mid-stream.
    # Legitimate blanks in delay/time/cause columns (such as cancelled or diverted flights,
    # or flights with no delay cause) stay as NaN so downstream analysis handles them cleanly.
    for col in NUMERIC_COLUMNS:
        cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")

    # A flight record without an airline code cannot be attributed to a carrier
    if AIRLINE_COL in cleaned.columns:
        cleaned = cleaned.dropna(subset=[AIRLINE_COL])

    return cleaned


def stream_flight_chunks(
    file_paths: tuple[Path, ...] = DATA_FILES,
    chunk_size: int = CHUNK_SIZE,
):

#The NaNs are expected. The delay-cause columns are only filled for flights delayed 15+ minutes; rows 0–3 were on time, 
# and row 4 was delayed, so it has values, which matters for AirlineCarrier. 
#pandas .sum() skips NaN automatically, so the cause totals will still be correct

    """
    Purpose:
        Iterates over each zip file, verifies it exists, reads it in chunks via
        pd.read_csv(..., compression="zip", chunksize=..., low_memory=False),
        cleans each chunk with clean_chunk(), and yields the result while
        wrapping read/cleaning errors in a clear RuntimeError.
        
    Input:
        file_paths (tuple[Path, ...]): Tuple of zip archive paths to process.
        chunk_size (int): Number of rows to read per chunk.

    Output:
        Generator yielding cleaned pandas DataFrame chunks one at a time.
        Raises RuntimeError if reading or cleaning a file fails.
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