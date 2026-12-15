"""
Module: test_analyzer.py
Project: Flight Delay and Airline Carrier Performance Analyzer
Course: AAI 551
Authors: Cinchan Harikrishna, Ryan Grigoletto
Description: pytest tests for the analyzer, run with "python -m pytest"
from the project folder. Most tests build a few flights by hand with
make_flights() so the expected numbers are easy to check; the last one runs
the notebook's loading and analysis pipeline on the real January data.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from airline_carrier import CAUSE_COLUMNS, AirlineCarrier
from data_loader import (
    DATA_FILES, NUMERIC_COLUMNS, clean_chunk, stream_flight_chunks,
    verify_file_exists,
)
from delay_patterns import DelayPatterns, month_to_season

# Project folder (one level above tests/), so data paths work from anywhere
PROJECT_DIR = Path(__file__).resolve().parent.parent


def make_flights(rows):
    """
    Build a small BTS-style DataFrame for the tests.

    Args:
        rows (list): (carrier, month, arrival_delay, status) tuples, where
            status is "ok", "cancelled" or "diverted" (use None as the delay
            for flights that never arrived).

    Returns:
        pd.DataFrame: One flight per row with every column the analyzer
            needs. Like the real data, flights that never arrived have blank
            arrival values, and late minutes are filled in as CARRIER_DELAY.
    """
    records = []
    for carrier, month, delay, status in rows:
        arrived = status == "ok"
        late = arrived and delay >= 15
        record = {
            "MONTH": month,
            "OP_UNIQUE_CARRIER": carrier,
            "CANCELLED": float(status == "cancelled"),
            "DIVERTED": float(status == "diverted"),
            "ARR_DEL15": float(late) if arrived else np.nan,
            "ARR_DELAY": float(delay) if arrived else np.nan,
        }
        # BTS only fills the cause columns for flights 15+ minutes late
        record.update(dict.fromkeys(CAUSE_COLUMNS, np.nan))
        if late:
            record["CARRIER_DELAY"] = float(delay)
        records.append(record)
    return pd.DataFrame(records)


def test_rank_carriers_by_on_time_percentage():
    """Carriers are ranked from highest to lowest on-time percentage."""
    # Arrival delays in minutes (15+ is late):
    # AA is 25% on time, DL is 100%, and UA is 50%
    delays = {"AA": [30, 30, 30, 0], "DL": [0, 0, 0, 0], "UA": [30, 30, 0, 0]}
    flights = make_flights([(code, 1, delay, "ok")
                            for code, carrier_delays in delays.items()
                            for delay in carrier_delays])

    patterns = DelayPatterns()
    patterns.add_flights(flights)
    ranked = patterns.rank_carriers()

    # Best first: neither alphabetical nor the order the rows were added in
    assert [carrier.carrier_code for carrier in ranked] == ["DL", "UA", "AA"]
    assert [carrier.on_time_percentage() for carrier in ranked] == [100.0, 50.0, 25.0]


def test_cancelled_flights_excluded_from_averages():
    """Cancelled and diverted flights count as flights but not in averages."""
    flights = make_flights([
        ("DL", 1, 10, "ok"),
        ("DL", 1, 40, "ok"),
        ("DL", 1, None, "cancelled"),
        ("DL", 1, None, "diverted"),
    ])
    carrier = AirlineCarrier("DL")
    carrier.add_flights(flights)

    assert len(carrier) == 4
    assert carrier.cancelled == 1
    assert carrier.diverted == 1
    assert carrier.completed == 2
    # Only the two flights that arrived: (10 + 40) / 2, and 1 of 2 on time
    assert carrier.average_arrival_delay() == 25.0
    assert carrier.on_time_percentage() == 50.0


def test_monthly_totals_add_up_across_chunks():
    """A month split across chunks is counted once and matches the carriers."""
    first_chunk = make_flights([("AA", 1, 0, "ok"), ("AA", 1, 30, "ok")])
    # The second chunk finishes January and starts February
    second_chunk = make_flights([
        ("AA", 1, None, "cancelled"),
        ("DL", 1, 5, "ok"),
        ("DL", 2, 60, "ok"),
        ("DL", 2, 0, "ok"),
    ])
    patterns = DelayPatterns()
    patterns.add_flights(first_chunk)
    patterns.add_flights(second_chunk)
    monthly = patterns.monthly_summary()

    assert list(monthly.index) == [1, 2]
    assert list(monthly["flights"]) == [4, 2]
    # January: 3 of its 4 flights arrived and 2 of those were on time
    assert monthly.loc[1, "on_time_pct"] == pytest.approx(66.67)
    assert monthly.loc[1, "cancel_pct"] == 25.0
    assert monthly.loc[2, "avg_delay"] == 30.0
    # The carriers' own counts agree with the monthly totals
    assert sum(len(carrier) for carrier in patterns.carriers.values()) == 6
    assert sum(carrier.completed for carrier in patterns.carriers.values()) == 5


def test_seasonal_summary_groups_months_into_seasons():
    """December and January are both winter; empty seasons are skipped."""
    flights = make_flights([
        ("AA", 12, 0, "ok"),
        ("AA", 1, 30, "ok"),
        ("AA", 7, 0, "ok"),
    ])
    patterns = DelayPatterns()
    patterns.add_flights(flights)
    seasonal = patterns.seasonal_summary()

    assert list(seasonal.index) == ["Winter", "Summer"]
    assert list(seasonal["flights"]) == [2, 1]
    assert seasonal.loc["Winter", "on_time_pct"] == 50.0


def test_cause_breakdown_adds_up_every_carrier():
    """Delay-cause minutes are summed across carriers, largest cause first."""
    flights = make_flights([("AA", 1, 30, "ok"), ("DL", 1, 90, "ok")])
    # Move DL's 90 late minutes from the carrier cause to weather
    flights.loc[1, "CARRIER_DELAY"] = np.nan
    flights.loc[1, "WEATHER_DELAY"] = 90.0
    patterns = DelayPatterns()
    patterns.add_flights(flights)
    breakdown = patterns.cause_breakdown()

    assert list(breakdown.index[:2]) == ["Weather", "Carrier"]
    assert list(breakdown["minutes"][:2]) == [90.0, 30.0]
    assert list(breakdown["share_pct"][:2]) == [75.0, 25.0]
    assert breakdown["share_pct"].sum() == 100.0


def test_carriers_in_all_months():
    """Only airlines that flew in every loaded month are returned."""
    patterns = DelayPatterns()
    assert patterns.carriers_in_all_months() == set()

    patterns.add_flights(make_flights([
        ("AA", 1, 0, "ok"),
        ("AA", 2, 0, "ok"),
        ("DL", 1, 0, "ok"),
    ]))
    assert patterns.carriers_in_all_months() == {"AA"}


def test_bad_input_raises_clear_errors():
    """Bad input stops with a ValueError instead of giving wrong numbers."""
    patterns = DelayPatterns()
    # Nothing has been loaded yet
    with pytest.raises(ValueError):
        patterns.rank_carriers()
    with pytest.raises(ValueError):
        patterns.monthly_summary()

    # A chunk missing a column is rejected before anything is counted
    flights = make_flights([("AA", 1, 0, "ok")])
    with pytest.raises(ValueError, match="DIVERTED"):
        patterns.add_flights(flights.drop(columns=["DIVERTED"]))
    assert len(patterns) == 0
    assert patterns.monthly_totals == {}

    patterns.add_flights(flights)
    with pytest.raises(ValueError, match="Unknown ranking"):
        patterns.rank_carriers(by="distance")
    with pytest.raises(ValueError):
        month_to_season(13)
    with pytest.raises(ValueError):
        AirlineCarrier("  ")


def test_verify_file_exists():
    """A missing data file raises FileNotFoundError; a real one passes."""
    with pytest.raises(FileNotFoundError):
        verify_file_exists(PROJECT_DIR / "data" / "raw" / "2024_01.zip")
    verify_file_exists(PROJECT_DIR / "data" / "raw" / "2025_01.zip")


def test_clean_chunk_fixes_bad_values():
    """Non-numeric text becomes NaN and rows without an airline are dropped."""
    raw = pd.DataFrame({column: ["5", "abc", "7"] for column in NUMERIC_COLUMNS})
    raw["OP_UNIQUE_CARRIER"] = ["AA", "DL", None]
    cleaned = clean_chunk(raw)

    assert list(cleaned["OP_UNIQUE_CARRIER"]) == ["AA", "DL"]
    assert cleaned["ARR_DELAY"].iloc[0] == 5
    assert np.isnan(cleaned["ARR_DELAY"].iloc[1])

    with pytest.raises(ValueError):
        clean_chunk(raw.drop(columns=["ARR_DELAY"]))


def test_notebook_pipeline_runs_on_one_month():
    """The notebook's loader and analyzer process the real January data."""
    patterns = DelayPatterns()
    for chunk in stream_flight_chunks((PROJECT_DIR / DATA_FILES[0],)):
        patterns.add_flights(chunk)

    assert len(patterns) == 14
    assert sum(len(carrier) for carrier in patterns.carriers.values()) == 539_747
    assert list(patterns.monthly_summary().index) == [1]
    assert len(patterns.rank_carriers()) == 14
    assert patterns.cause_breakdown()["minutes"].sum() > 0
