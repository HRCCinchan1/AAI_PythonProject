# Flight Delay and Airline Carrier Performance Analyzer

AAI 551 group project. It reads every U.S. domestic flight reported to the Bureau of Transportation Statistics in 2025 (about 7 million flights) and compares how the airlines performed: which carriers arrive on time most often, how delays change by month and season, and what causes the delay minutes.

## Team

| Name | Stevens email | Stevens ID |
|---|---|---|
| Cinchan Harikrishna | charikri@stevens.edu | 20052514 |
| Ryan Grigoletto | rgrigole@stevens.edu | 10479058 |

## Video

Cinchan is producing the project video. The unlisted YouTube link will be added after upload.

## File Structure

```
AAI_PythonProject/
├── data/raw/2025_01.zip … 2025_12.zip   BTS on-time data, one zip per month
├── data_loader.py       Checks the data files exist, streams them in chunks, cleans each chunk
├── airline_carrier.py   AirlineCarrier class: one airline's flights, on-time %, delays and causes
├── delay_patterns.py    DelayPatterns class: holds every AirlineCarrier, ranks carriers,
│                        monthly/seasonal/cause analysis and charts
├── main.ipynb           Runs the full analysis on all of 2025 with tables and charts
├── tests/
│   └── test_analyzer.py pytest tests
├── conftest.py          Lets pytest import the project modules
├── requirements.txt     Python libraries
└── README.md
```

## Environment

- **Python version:** 3.12.4 (any Python 3.12.x works)
- **Jupyter kernel:** `Python 3.12 (AAI_PythonProject)`
- **Libraries:** pandas, numpy, matplotlib, pytest, jupyter, ipykernel (listed in `requirements.txt`)
- **Editor used:** VS Code with the Python and Jupyter extensions

## Data Source

- **Source:** U.S. Bureau of Transportation Statistics (BTS), TranStats:
  Reporting Carrier On-Time Performance (1987–present)
  https://www.transtats.bts.gov/
- **Data used:** January–December 2025, 31 selected fields
- **Location in repo:** `data/raw/2025_01.zip` through `data/raw/2025_12.zip`
- The data is included in the repository; no separate download is needed.

## Setup Instructions

### Mac

1. Install Python 3.12 from https://www.python.org/downloads/ if it is not already installed.
2. Open Terminal and clone the repository:
   ```
   git clone https://github.com/HRCCinchan1/AAI_PythonProject.git
   cd AAI_PythonProject
   ```
3. Create and activate a virtual environment:
   ```
   python3.12 -m venv .venv
   source .venv/bin/activate
   ```
4. Install the required libraries:
   ```
   pip install -r requirements.txt
   ```
5. Register the Jupyter kernel:
   ```
   python -m ipykernel install --user --name aai_pythonproject --display-name "Python 3.12 (AAI_PythonProject)"
   ```

### Windows

1. Install Python 3.12 from https://www.python.org/downloads/. During installation, check **"Add Python to PATH"**.
2. Open Command Prompt and clone the repository:
   ```
   git clone https://github.com/HRCCinchan1/AAI_PythonProject.git
   cd AAI_PythonProject
   ```
3. Create and activate a virtual environment:
   ```
   py -3.12 -m venv .venv
   .venv\Scripts\activate
   ```
4. Install the required libraries:
   ```
   pip install -r requirements.txt
   ```
5. Register the Jupyter kernel:
   ```
   python -m ipykernel install --user --name aai_pythonproject --display-name "Python 3.12 (AAI_PythonProject)"
   ```

## How to Run

Do the setup above once, then from the project folder with the virtual environment active:

1. **Run the analysis notebook:** open `main.ipynb` in VS Code (or run `jupyter notebook main.ipynb`), choose the kernel **Python 3.12 (AAI_PythonProject)**, then **Restart** and **Run All**. Loading all 12 months takes under a minute.
2. **Run the tests:**
   ```
   python -m pytest
   ```
3. **Optional, try each module on its own** (each one has a small demo):
   ```
   python data_loader.py
   python airline_carrier.py
   python delay_patterns.py
   ```

Run these from the project folder, because the data paths (`data/raw/...`) are relative to it.

## Requirements Mapping

Where each course requirement is met in the code.

### Part 1 (all required)

| # | Requirement | Where it is met |
|---|---|---|
| 1 | 2 meaningful classes with a relationship | `AirlineCarrier` (`airline_carrier.py`) tracks one airline's flights and stats. `DelayPatterns` (`delay_patterns.py`) analyzes all airlines. **Composition:** `DelayPatterns.add_flights()` creates and owns one `AirlineCarrier` per airline in its `carriers` dict. |
| 2 | 2+ meaningful functions | `data_loader.py`: `verify_file_exists()`, `clean_chunk()`, `stream_flight_chunks()`. `delay_patterns.py`: `month_to_season()`, `compute_rates()`. |
| 3 | 2+ advanced libraries | **pandas:** chunked `read_csv()` of the zip files, `groupby()` by month and carrier, summary tables. **numpy:** `DelayPatterns.cause_breakdown()` adds up cause minutes with `np.zeros` and `np.round`. **matplotlib:** `plot_carrier_ranking()`, `plot_monthly_trend()`, `plot_delay_causes()`. |
| 4 | 2+ distinct exception cases | `FileNotFoundError` in `verify_file_exists()` for a missing data file. `ValueError` in `clean_chunk()` and `DelayPatterns.add_flights()` for missing columns, in `AirlineCarrier.__init__()` for an empty carrier code, and in `rank_carriers()` for no data or an unknown ranking. `KeyError` in `AirlineCarrier.add_flights()` for missing columns. `stream_flight_chunks()` wraps read or cleaning errors in a `RuntimeError`. |
| 5 | 2+ functional pytest tests | `tests/test_analyzer.py`: carriers are ranked in the correct on-time order; cancelled flights are left out of the delay averages. Run with `python -m pytest`. |
| 6 | Meaningful data I/O | `stream_flight_chunks()` reads the 12 monthly BTS zip files (`data/raw/2025_01.zip` to `2025_12.zip`) with `pd.read_csv(compression="zip", chunksize=...)`. |
| 7 | 2+ loops and 2+ if statements | **Loops:** `stream_flight_chunks()` (each file, then each chunk), `DelayPatterns.add_flights()` (each month, then each carrier), `AirlineCarrier.add_flights()` (each delay cause). **If statements:** `month_to_season()`, `rank_carriers()`, `AirlineCarrier.on_time_percentage()`, `verify_file_exists()`. |
| 8 | 2+ mutable and 2+ immutable types | **Mutable:** list `NUMERIC_COLUMNS` (`data_loader.py`); dicts `DelayPatterns.carriers` and `monthly_totals`; set per month in `DelayPatterns.month_carriers`. **Immutable:** tuples `DATA_FILES`, `CAUSE_COLUMNS`, `SEASON_ORDER`; string `carrier_code`; int `CHUNK_SIZE`; tuple returned by `AirlineCarrier.summary()`. |
| 9 | `__str__()` and an operator overload | `AirlineCarrier`: `__str__`, `__len__`, `__lt__` (lets `sorted()` order carriers by on-time %). `DelayPatterns`: `__str__`, `__len__`. |
| 10 | Docstrings, header info and comments | Every module opens with a header docstring (module, project, course, authors, description). Every class and function has a docstring, and the code has comments explaining each step. |
| 11 | `__name__` | `data_loader.py`, `airline_carrier.py` and `delay_patterns.py` each have an `if __name__ == "__main__":` demo block. |

### Part 2 (4 required, 5 used)

| Requirement | Where it is met |
|---|---|
| List comprehension | Missing-column checks in `clean_chunk()`, `AirlineCarrier.add_flights()` and `DelayPatterns.add_flights()`; `codes` and `on_time` lists in `plot_carrier_ranking()`. (`AirlineCarrier.monthly_on_time()` also uses a dict comprehension.) |
| Built-in module | `pathlib` in `data_loader.py` (`Path(...).is_file()` checks each data file); `calendar` in `delay_patterns.py` for month names. |
| Generator | `stream_flight_chunks()` yields one cleaned data chunk at a time, so the full year (about 7 million rows) is never held in memory. |
| Lambda | `DelayPatterns.rank_carriers()` uses `sorted(..., key=lambda carrier: ...)` to rank carriers by on-time % or by average delay. |
| Set operations | `DelayPatterns.carriers_in_all_months()` uses `set.intersection()` to find the airlines that flew in every month. |

## Contributions

- **Cinchan Harikrishna:** repository and environment setup, BTS data download, `data_loader.py` (file checks, chunk generator, cleaning, error handling), and `airline_carrier.py` (`AirlineCarrier` class). Cinchan is producing the project video.
- **Ryan Grigoletto:** `delay_patterns.py` (`DelayPatterns` class, rankings, trends, delay causes, and charts), the full-year `main.ipynb` workflow, `tests/test_analyzer.py`, and the README setup and requirements documentation.
