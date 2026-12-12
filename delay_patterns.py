"""
Module: delay_patterns.py
Project: Flight Delay and Airline Carrier Performance Analyzer
Course: AAI 551
Authors: Cinchan Harikrishna, Ryan Grigoletto
Description: Defines the DelayPatterns class, which holds one AirlineCarrier
object per airline (composition) and analyzes delays across all of them:
carrier rankings, month-by-month and seasonal trends, the breakdown of delay
minutes by cause, and matplotlib charts of each.
"""

import calendar

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from airline_carrier import AirlineCarrier, REQUIRED_FLIGHT_COLUMNS

# BTS delay-cause columns mapped to readable labels for tables and charts
DELAY_CAUSES = {
    "CARRIER_DELAY": "Carrier",
    "WEATHER_DELAY": "Weather",
    "NAS_DELAY": "Air traffic (NAS)",
    "SECURITY_DELAY": "Security",
    "LATE_AIRCRAFT_DELAY": "Late aircraft",
}

SEASON_ORDER = ("Winter", "Spring", "Summer", "Fall")


def month_to_season(month):
    """
    Return the season name for a month number.

    Args:
        month (int): Month number from 1 to 12.

    Returns:
        str: "Winter", "Spring", "Summer", or "Fall".

    Raises:
        ValueError: If month is not between 1 and 12.
    """
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Spring"
    if month in (6, 7, 8):
        return "Summer"
    if month in (9, 10, 11):
        return "Fall"
    raise ValueError(f"Invalid month: {month}")


def compute_rates(totals):
    """
    Turn a table of flight totals into on-time, delay, and cancellation rates.

    Args:
        totals (pd.DataFrame): Rows of totals with the columns "flights",
            "cancelled", "completed", "on_time", "delay_minutes", and
            "delay_count".

    Returns:
        pd.DataFrame: The number of flights plus on-time %, average arrival
            delay (minutes), and cancellation % for each row.
    """
    rates = pd.DataFrame(index=totals.index)
    rates["flights"] = totals["flights"]
    # Cancelled and diverted flights never arrived, so the on-time and delay
    # figures only count completed flights
    rates["on_time_pct"] = 100 * totals["on_time"] / totals["completed"]
    rates["avg_delay"] = totals["delay_minutes"] / totals["delay_count"]
    rates["cancel_pct"] = 100 * totals["cancelled"] / totals["flights"]
    return rates.round(2)


class DelayPatterns:
    """
    Analyzes flight delays across every airline in the BTS data.

    DelayPatterns is built up one chunk of flight data at a time. It creates
    and owns one AirlineCarrier object per airline (composition), which keeps
    that airline's stats, and keeps its own running totals for each month
    across all airlines, so the full year never has to be held in memory.

    Attributes:
        carriers (dict): Airline code -> AirlineCarrier object.
        monthly_totals (dict): Month number -> dict of flight totals.
        month_carriers (dict): Month number -> set of airline codes that flew.
    """

    def __init__(self):
        """Create an empty DelayPatterns with no flight data yet."""
        self.carriers = {}
        self.monthly_totals = {}
        self.month_carriers = {}

    def add_flights(self, flights):
        """
        Add one chunk of flight data to the running totals and carriers.

        Args:
            flights (pd.DataFrame): BTS on-time performance rows.

        Raises:
            ValueError: If flights is missing a column that DelayPatterns or
                AirlineCarrier needs.
        """
        # Check every needed column first, so a bad chunk is rejected
        # before any totals are updated
        missing = [column for column in REQUIRED_FLIGHT_COLUMNS
                   if column not in flights.columns]
        if missing:
            raise ValueError(f"Flight data is missing columns: {missing}")

        # Update each month's totals (a chunk may hold one month or several)
        for month, month_flights in flights.groupby("MONTH"):
            month = int(month)
            totals = self.monthly_totals.setdefault(month, {
                "flights": 0, "cancelled": 0, "completed": 0,
                "on_time": 0, "delay_minutes": 0.0, "delay_count": 0,
            })
            # Completed flights are neither cancelled nor diverted, the same
            # rule AirlineCarrier uses, so the two sets of numbers agree
            completed = month_flights[(month_flights["CANCELLED"] != 1)
                                      & (month_flights["DIVERTED"] != 1)]
            totals["flights"] += len(month_flights)
            totals["cancelled"] += int((month_flights["CANCELLED"] == 1).sum())
            totals["completed"] += len(completed)
            totals["on_time"] += int((completed["ARR_DEL15"] == 0).sum())
            totals["delay_minutes"] += float(completed["ARR_DELAY"].sum())
            totals["delay_count"] += int(completed["ARR_DELAY"].count())

            # Remember which airlines flew this month for set comparisons
            codes = month_flights["OP_UNIQUE_CARRIER"].unique()
            self.month_carriers.setdefault(month, set()).update(codes)

        # Hand each airline its own flights, creating the carrier if new
        for code, carrier_flights in flights.groupby("OP_UNIQUE_CARRIER"):
            if code not in self.carriers:
                self.carriers[code] = AirlineCarrier(code)
            self.carriers[code].add_flights(carrier_flights)

    def rank_carriers(self, by="on_time"):
        """
        Rank the carriers from best to worst.

        Args:
            by (str): "on_time" ranks by highest on-time percentage;
                "delay" ranks by lowest average arrival delay.

        Returns:
            list: AirlineCarrier objects, best first.

        Raises:
            ValueError: If no flights have been added or by is not recognized.
        """
        if not self.carriers:
            raise ValueError("No carriers to rank. Add flight data first.")
        if by == "on_time":
            return sorted(self.carriers.values(),
                          key=lambda carrier: carrier.on_time_percentage(),
                          reverse=True)
        if by == "delay":
            return sorted(self.carriers.values(),
                          key=lambda carrier: carrier.average_arrival_delay())
        raise ValueError(f"Unknown ranking '{by}'. Use 'on_time' or 'delay'.")

    def carriers_in_all_months(self):
        """
        Find the airlines that flew in every month that has been added.

        Returns:
            set: Airline codes present in all months (empty if no data yet).
        """
        if not self.month_carriers:
            return set()
        return set.intersection(*self.month_carriers.values())

    def _totals_table(self):
        """
        Return the monthly totals as a DataFrame with one row per month.

        Raises:
            ValueError: If no flights have been added yet.
        """
        if not self.monthly_totals:
            raise ValueError("No flight data. Add flight data first.")
        totals = pd.DataFrame.from_dict(self.monthly_totals, orient="index")
        return totals.sort_index()

    def monthly_summary(self):
        """
        Summarize delays for each month across all carriers.

        Returns:
            pd.DataFrame: One row per month with flights, on-time %,
                average arrival delay, and cancellation %.

        Raises:
            ValueError: If no flights have been added yet.
        """
        return compute_rates(self._totals_table().rename_axis("MONTH"))

    def seasonal_summary(self):
        """
        Summarize delays for each season across all carriers.

        Returns:
            pd.DataFrame: One row per season (Winter, Spring, Summer, Fall)
                with flights, on-time %, average delay, and cancellation %.

        Raises:
            ValueError: If no flights have been added yet.
        """
        totals = self._totals_table()
        seasonal = totals.groupby(totals.index.map(month_to_season)).sum()
        # Put the seasons in calendar order, skipping any with no data
        order = [season for season in SEASON_ORDER if season in seasonal.index]
        return compute_rates(seasonal.loc[order].rename_axis("SEASON"))

    def cause_breakdown(self):
        """
        Break down total delay minutes by cause across every carrier.

        Returns:
            pd.DataFrame: Minutes and percentage share for each cause,
                largest first.

        Raises:
            ValueError: If no delay-cause minutes have been added yet.
        """
        # Add up each carrier's own delay-cause totals
        minutes = np.zeros(len(DELAY_CAUSES))
        for carrier in self.carriers.values():
            cause_totals = carrier.delay_cause_totals()
            minutes += [cause_totals[cause] for cause in DELAY_CAUSES]
        if minutes.sum() == 0:
            raise ValueError("No delay-cause data. Add flight data first.")
        breakdown = pd.DataFrame({
            "minutes": minutes,
            "share_pct": np.round(100 * minutes / minutes.sum(), 2),
        }, index=list(DELAY_CAUSES.values()))
        return breakdown.sort_values("minutes", ascending=False)

    def plot_carrier_ranking(self):
        """Draw a bar chart of every carrier's on-time percentage, best first."""
        ranked = self.rank_carriers()
        codes = [carrier.carrier_code for carrier in ranked]
        on_time = [carrier.on_time_percentage() for carrier in ranked]

        fig, ax = plt.subplots(figsize=(10, 5))
        ax.bar(codes, on_time, color="steelblue")
        ax.set_title("On-Time Arrival Rate by Carrier")
        ax.set_xlabel("Carrier")
        ax.set_ylabel("On-time arrivals (%)")
        # Start the y-axis near the lowest bar so the differences are visible
        ax.set_ylim(min(on_time) - 5, 100)
        plt.tight_layout()
        plt.show()

    def plot_monthly_trend(self):
        """Draw a line chart of the on-time percentage for each month."""
        summary = self.monthly_summary()
        months = [calendar.month_abbr[month] for month in summary.index]

        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(months, summary["on_time_pct"], marker="o", color="steelblue")
        ax.set_title("Monthly On-Time Arrival Rate (All Carriers)")
        ax.set_xlabel("Month")
        ax.set_ylabel("On-time arrivals (%)")
        ax.grid(alpha=0.3)
        plt.tight_layout()
        plt.show()

    def plot_delay_causes(self):
        """Draw a horizontal bar chart of each cause's share of delay minutes."""
        breakdown = self.cause_breakdown()

        fig, ax = plt.subplots(figsize=(8, 4))
        ax.barh(breakdown.index, breakdown["share_pct"], color="indianred")
        ax.invert_yaxis()  # largest cause on top
        ax.set_title("Share of Delay Minutes by Cause")
        ax.set_xlabel("Share of total delay minutes (%)")
        plt.tight_layout()
        plt.show()

    def __str__(self):
        """Return a one-line summary of how much data has been added."""
        total_flights = sum(totals["flights"]
                            for totals in self.monthly_totals.values())
        return (f"DelayPatterns: {len(self.carriers)} carriers, "
                f"{len(self.monthly_totals)} months, {total_flights:,} flights")

    def __len__(self):
        """Return the number of carriers being tracked."""
        return len(self.carriers)


if __name__ == "__main__":
    from data_loader import DATA_FILES, stream_flight_chunks

    # Quick demo on January 2025 data, read in chunks by data_loader
    patterns = DelayPatterns()
    for chunk in stream_flight_chunks(DATA_FILES[:1]):
        patterns.add_flights(chunk)
    print(patterns)

    print("\nCarriers ranked by on-time arrival rate:")
    for rank, carrier in enumerate(patterns.rank_carriers(), start=1):
        print(f"{rank:2}. {carrier}")

    print("\nMonthly summary:")
    print(patterns.monthly_summary())
    print("\nDelay minutes by cause:")
    print(patterns.cause_breakdown())
