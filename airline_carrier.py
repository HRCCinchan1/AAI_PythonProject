"""
Module: airline_carrier.py
Project: Flight Delay and Airline Carrier Performance Analyzer
Course: AAI 551
Authors: Cinchan Harikrishna, Ryan Grigoletto
Description: Defines a tracker class that accumulates flight counts,
cancellation/diversion totals, on-time performance, arrival delay sums,
delay causes, and monthly metrics for a single airline carrier 
""" 
import pandas as pd

CAUSE_COLUMNS: tuple[str, ...] = (
    "CARRIER_DELAY",
    "WEATHER_DELAY",
    "NAS_DELAY",
    "SECURITY_DELAY",
    "LATE_AIRCRAFT_DELAY",
)

CARRIER_NAMES: dict[str, str] = {
    "AA": "American Airlines",
    "AS": "Alaska Airlines",
    "B6": "JetBlue Airways",
    "DL": "Delta Air Lines",
    "F9": "Frontier Airlines",
    "G4": "Allegiant Air",
    "HA": "Hawaiian Airlines",
    "MQ": "Envoy Air",
    "NK": "Spirit Airlines",
    "OH": "PSA Airlines",
    "OO": "SkyWest Airlines",
    "UA": "United Airlines",
    "WN": "Southwest Airlines",
    "YX": "Republic Airways",
}

REQUIRED_FLIGHT_COLUMNS: tuple[str, ...] = (
    "OP_UNIQUE_CARRIER",
    "MONTH",
    "CANCELLED",
    "DIVERTED",
    "ARR_DEL15",
    "ARR_DELAY",
    *CAUSE_COLUMNS,
)

class AirlineCarrier:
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
        self.name: str = CARRIER_NAMES.get(self.carrier_code, self.carrier_code)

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

    def add_flights(self, chunk: pd.DataFrame) -> None:
        """
        Purpose:
        Validates required columns, filters rows to self.carrier_code, updates
        total/cancelled/diverted counts, isolates completed flights (excluding
        cancelled and diverted flights), updates completed/on-time/delay stats,
        accumulates delay causes, and updates monthly [completed, on_time]
        counts.

        Input:
            chunk (pd.DataFrame): A DataFrame chunk of flight records (typically
            yielded by stream_flight_chunks()).

        Output:
            None. Updates the carrier's flight counts, status counts, arrival
            delay totals, delay cause totals, and monthly counts in place.
            Raises KeyError if any required column is missing from chunk.

        """
        # 1. Check that all required columns exist in the chunk
        missing_cols = [
            col for col in REQUIRED_FLIGHT_COLUMNS if col not in chunk.columns
        ]
        if missing_cols:
            raise KeyError(
                f"Chunk is missing required column(s): {', '.join(missing_cols)}"
            )

        # 2. Keep only rows belonging to this airline (normalized to uppercase)
        carrier_mask = (
            chunk["OP_UNIQUE_CARRIER"].astype(str).str.strip().str.upper()
            == self.carrier_code
        )
        carrier_rows = chunk.loc[carrier_mask]
        if carrier_rows.empty:
            return

        self.total_flights += len(carrier_rows)
        self.cancelled += int((carrier_rows["CANCELLED"] == 1).sum())
        self.diverted += int((carrier_rows["DIVERTED"] == 1).sum())

        # 3. Completed flights are neither cancelled nor diverted.
        # Cancelled and diverted flights have NaN in ARR_DEL15 and ARR_DELAY,
        # which is the reason for excluding them before computing arrival/delay metrics.
        completed_mask = (carrier_rows["CANCELLED"] != 1) & (
            carrier_rows["DIVERTED"] != 1
        )
        completed_rows = carrier_rows.loc[completed_mask]

        self.completed += len(completed_rows)
        self.on_time += int((completed_rows["ARR_DEL15"] == 0).sum())
        self.arrival_delay_sum += float(completed_rows["ARR_DELAY"].sum())
        self.arrival_delay_count += int(completed_rows["ARR_DELAY"].count())

        # 4. Accumulate delay causes over completed rows.
        # Cause columns are NaN when a flight had no delay or when that specific
        # delay cause did not apply; .sum() skips NaN values automatically.
        for cause in CAUSE_COLUMNS:
            self.cause_totals[cause] += float(completed_rows[cause].sum())

        # 5. Update monthly counts: month - [completed, on_time]
        if not completed_rows.empty:
            for month_val, month_group in completed_rows.groupby("MONTH"):
                if pd.isna(month_val):
                    continue
                month_key = int(month_val)
                if month_key not in self.monthly_counts:
                    self.monthly_counts[month_key] = [0, 0]

                month_completed = len(month_group)
                month_on_time = int((month_group["ARR_DEL15"] == 0).sum())
                self.monthly_counts[month_key][0] += month_completed
                self.monthly_counts[month_key][1] += month_on_time

    def on_time_percentage(self) -> float:
        """
        Input:
            None.

        Output:
            float: Percentage of completed flights that arrived on time
                (0.0 to 100.0).

        Edge cases & Purpose:
            Divides self.on_time by self.completed and multiplies by 100. If
            self.completed is 0, returns 0.0 to avoid division by zero.
        """
        if self.completed == 0:
            return 0.0
        return (self.on_time / self.completed) * 100

    def average_arrival_delay(self) -> float:
        """
        Input:
            None.

        Output:
            float: Mean arrival delay across recorded completed flights.

        Edge cases & Purpose: 
            Divides self.arrival_delay_sum by self.arrival_delay_count. If
            self.arrival_delay_count is 0, returns 0.0 to avoid division by
            zero.
        """
        if self.arrival_delay_count == 0:
            return 0.0
        return self.arrival_delay_sum / self.arrival_delay_count

    def delay_cause_totals(self) -> dict[str, float]:
        """
        Input:
            None.

        Output:
            dict[str, float]: Shallow copy mapping each delay cause column to its
                accumulated total.

        Edge cases & Purpose:
            Returns a new dict via dict(self.cause_totals) so callers cannot
            mutate internal state directly. If no delay-cause values were added,
            returns each cause mapped to 0.
        """
        return dict(self.cause_totals)

    def monthly_on_time(self) -> dict[int, float]:
        """
        Input:
            None.

        Output:
            dict[int, float]: Mapping of month number to on-time percentage
                for months with at least one completed flight.

        Edge cases & Purpose:
            Uses a dictionary comprehension over self.monthly_counts (where
            values are [completed, on_time]) and skips any month whose
            completed count is 0 to prevent division by zero. Returns an empty
            dict if no monthly counts have been recorded.
        """
        return {
            month: (counts[1] / counts[0]) * 100
            for month, counts in self.monthly_counts.items()
            if counts[0] > 0
        }

    def summary(self) -> tuple[str, int, float, float]:
        """
        Input:
            None.

        Output:
            tuple[str, int, float, float]: Tuple of (carrier_code,
                total_flights, on_time_percentage, average_arrival_delay)
                with percentages and delays rounded to 2 decimal places.

        Edge cases & Purpose:
            Delegates to on_time_percentage() and average_arrival_delay(), so
            zero-flight or zero-delay edge cases safely become 0.0 rather than
            raising ZeroDivisionError.
        """
        return (
            self.carrier_code,
            self.total_flights,
            round(self.on_time_percentage(), 2),
            round(self.average_arrival_delay(), 2),
        )

    def __str__(self) -> str:
        """
        Purpose:
            Formats self.carrier_code, self.total_flights (with comma
            separators), self.on_time_percentage(), and
            self.average_arrival_delay() into a readable summary string.

        Input:
            None.

        Output:
            str: Single-line summary of the carrier code, total flights,
                on-time percentage, and average arrival delay.
        """

        return (
            f"{self.name} ({self.carrier_code}) | {self.total_flights:,} flights | "
            f"{self.on_time_percentage():.2f}% on time | "
            f"avg delay {self.average_arrival_delay():.2f} min"
        )


    def __len__(self) -> int:
        """
        Purpose:
            Returns self.total_flights so len(carrier) works natively.

        Input:
            None.

        Output:
            int: Total number of flights recorded for this carrier.

        """
        return self.total_flights

    def __lt__(self, other: object) -> bool:
        """
        Purpose:
            Compares self.on_time_percentage() < other.on_time_percentage()
            when other is an AirlineCarrier, enabling sorting and ordering
            comparisons such as sorted(carriers).

        Input:
            other (object): Another object to compare against.

        Output:
            bool: True if this carrier's on-time percentage is strictly less
                than other's; returns NotImplemented if other is not an
                AirlineCarrier instance.

        """
        if not isinstance(other, AirlineCarrier):
            return NotImplemented
        return self.on_time_percentage() < other.on_time_percentage()

if __name__ == "__main__":
    # 1. Import the chunk generator from data_loader.py
    from data_loader import stream_flight_chunks

    # 2. Instantiate carriers for AA and DL
    aa = AirlineCarrier("AA")
    dl = AirlineCarrier("DL")

    # 3. Feed only the first 3 chunks to both carriers 
    max_chunks = 3
    for chunk_idx, chunk in enumerate(stream_flight_chunks(), start=1):
        aa.add_flights(chunk)
        dl.add_flights(chunk)
        if chunk_idx >= max_chunks:
            break

    # 4. Print summaries, lengths, cause totals, monthly on-time %, and the sorted order
    for carrier in (aa, dl):
        print(carrier)
        print("  len():", len(carrier))
        print("  delay_cause_totals():", carrier.delay_cause_totals())
        print("  monthly_on_time():", carrier.monthly_on_time())

    print("sorted([aa, dl]):", [str(c) for c in sorted([aa, dl])])

    # 5. Test invalid carrier_code handling 
    try:
        AirlineCarrier("")
    except ValueError as exc:
        print("Caught expected ValueError:", exc)
