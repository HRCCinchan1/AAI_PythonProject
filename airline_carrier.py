"""
Module: airline_carrier.py
Project: Flight Delay and Airline Carrier Performance Analyzer
Course: AAI 551
Authors: Cinchan Harikrishna, Ryan Grigoletto
Description: Defines a tracker class that accumulates flight counts,
cancellation/diversion totals, on-time performance, arrival delay sums,
delay causes, and monthly metrics for a single airline carrier 
""" 

CAUSE_COLUMNS: tuple[str, ...] = (
    "CARRIER_DELAY",
    "WEATHER_DELAY",
    "NAS_DELAY",
    "SECURITY_DELAY",
    "LATE_AIRCRAFT_DELAY",
)

REQUIRED_FLIGHT_COLUMNS: tuple[str, ...] = (
    "OP_UNIQUE_CARRIER",
    "MONTH",
    "CANCELLED",
    "DIVERTED",
    "ARR_DEL15",
    "ARR_DELAY",
    *CAUSE_COLUMNS,
)

class CarrierStats:
    """Tracks flight volume, delay totals, causes, and monthly stats for one carrier."""

    def __init__(self, carrier_code: str) -> None:
        """

        Purpose: Validates and normalizes the carrier code (stripped and uppercased) and
        initializes all numeric counters, cause totals, and monthly tracking
        structures to zero/empty defaults.
        
        Input:
            carrier_code (str): Airline carrier identifier (e.g., "DL" or " aa ").

        Output:
            None. Initializes tracking counters and dictionaries for the carrier.
            Raises ValueError if carrier_code is not a non-empty string.

        """
        if not isinstance(carrier_code, str) or not carrier_code.strip():
            raise ValueError(
                "carrier_code must be a non-empty string."
            )

        self.carrier_code: str = carrier_code.strip().upper()

        # Overall flight and delay counters
        self.total_flights: int = 0
        self.cancelled: int = 0
        self.diverted: int = 0
        self.completed: int = 0
        self.on_time: int = 0
        self.arrival_delay_sum: float = 0.0
        self.arrival_delay_count: int = 0

        # Dict comprehension mapping each delay cause column to an initial count/sum of 0
        self.cause_totals: dict[str, float] = {
            cause: 0 for cause in CAUSE_COLUMNS
        }

        # Monthly breakdown: month (int) -> [completed, on_time]
        self.monthly_counts: dict[int, list[int]] = {}
