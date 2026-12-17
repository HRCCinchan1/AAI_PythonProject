# Flight Delay and Airline Carrier Performance Analyzer

AAI 551 group project

![Passenger airplane with the question: Which is the best airline to choose to get to your destination on time?](images/from_canva.png)

*Banner made in Canva using a free Canva graphic.*

# Overview 

 This group project reads every U.S. domestic flight reported by the Bureau of Transportation Statistics in 2025 (about 7 million flights) and compares how the airlines performed giving insightful information on which airline carriers arrive on time most often, how delays change by month and season, and what causes the delay minutes. This project loads a full year of data, cleans the data, tracks each airline carrier for that year, ranks the airlines, ranks delay causes, and shows important trends through carts and key findings over time. The overall key findings can be found by running the main.ipynb file. 

## Team

| Name | Stevens email | Stevens ID |
|---|---|---|
| Cinchan Harikrishna | charikri@stevens.edu | 20052514 |
| Ryan Grigoletto | rgrigole@stevens.edu | 10479058 |

## Project Video

YouTube (unlisted): <https://youtu.be/GSB_TFi5TpM >

Project video including a project pitch, and a live demo of the program running.

## File Structure

```
AAI_PythonProject/
├── data/raw/2025_01.zip … 2025_12.zip   BTS on-time data, one zip per month
├── data_loader.py       Checks the data files exist, streams them in chunks, and then cleans each chunk
├── airline_carrier.py   AirlineCarrier class: holds each airline's flights, on-time %, delays and causes
├── delay_patterns.py    DelayPatterns class: holds every AirlineCarrier, and then ranks carriers, and gives monthly/seasonal/cause analysis and charts
├── main.ipynb           Runs the full analysis on all of 2025 with tables and charts
├── tests/
│   └── test_analyzer.py pytest tests to test program 
├── conftest.py          Allows pytest import the project modules
├── requirements.txt     Python libraries
└── README.md            Overall detailed instructions of how to run this program
```

## Environment

- **Python version:** 3.12.4 (any Python 3.12.x works)
- **Jupyter kernel:** `Python 3.12 (AAI_PythonProject)`
- **Libraries:** pandas, numpy, matplotlib, pytest, jupyter, ipykernel (listed in `requirements.txt`)
- **Editors used:** VS Code with the Python and Jupyter extensions

## Data Source

- **Source:** U.S. Bureau of Transportation Statistics (BTS), TranStats:
  Reporting Carrier On-Time Performance (1987–present)
  https://www.transtats.bts.gov/
- **Data used:** January–December 2025, 31 selected fields includes raw data on (date, airline, origin and destination, scheduled and actual times, delays, cancellations, diversions, distance and the five delay-cause columns)
- **Location in repo:** `data/raw/2025_01.zip` 
- The data is included in the Github repository so no separate download is needed.

## Setup Instructions

### Mac

1. Install Python 3.12 from https://www.python.org/downloads/ if it  not already installed. Check if already there by typing 
   python3.12 --version in terminal 

2. Open Terminal and clone the repository,
    Go to the folder where you want the project to sit in :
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
   Should get: Installed kernelspec aai_pythonproject in...(project path)

### Windows

1. Install Python 3.12 from https://www.python.org/downloads/. During installation, check **"Add Python to PATH"**. 
   Check if its already there: py -3.12 --version

2. Open Terminal and clone the repository,
   Go to the folder where you want the project to sit in :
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
   Should get: Installed kernelspec aai_pythonproject in...(project path)

## How to Run

Make sure to do setup above once, then from the project folder you are in with the virtual environment active:

1. **Run the analysis notebook:** open `main.ipynb` in VS Code in your choosen folder, choose the kernel **Python 3.12 (AAI_PythonProject)**, then hit **Restart** and **Run All**. Loading all 12 months takes under a minute. The results will print below for each block finally giving key findings table. 

In a virtual environment like Jupyter notebook, make sure environment active, run jupyter notebook main.ipynb. Click Kernel → Restart Kernel and Run All Cells. Make sure you see all blocks and most importantly the key findings table in printed out. 

2. **Run the tests:**
   ```
   python -m pytest
   ```
3. **To try each module on its own** (go to each one and run by follwing instructions there):
   ```
   python data_loader.py
   python airline_carrier.py
   python delay_patterns.py
   ```

Run these from the project folder, because the data paths (`data/raw/...`) are relative to it.

## Requirements Mapping

Where each course requirement is met in the code for both Part 1 and 2.

### Part 1 (all required)

| Requirement Part 1 | Where it is met |

| 1 | 2 meaningful well-defined classes with a relationship | `AirlineCarrier` (`airline_carrier.py`) tracks one airline's flights and stats. `DelayPatterns` (`delay_patterns.py`) analyzes all airlines. **Composition:** `DelayPatterns.add_flights()` creates and owns one `AirlineCarrier` per airline in its `carriers` dict. 

| 2 | 2+ meaningful well-defined functions | `data_loader.py`: `verify_file_exists()`, `clean_chunk()`, `stream_flight_chunks()`. `delay_patterns.py`: `month_to_season()`, `compute_rates()`. 

| 3 | 2+ advanced Python libraries | **pandas:** chunked `read_csv()` of the zip files, `groupby()` by month and carrier, summary tables. **numpy:** `DelayPatterns.cause_breakdown()` adds up cause minutes with `np.zeros` and `np.round`. **matplotlib:** `plot_carrier_ranking()`, `plot_monthly_trend()`, `plot_delay_causes()`. 

| 4 | 2+ distinct exception handling cases | `FileNotFoundError` in `verify_file_exists()` for a missing data file. `ValueError` in `clean_chunk()` and `DelayPatterns.add_flights()` for missing columns, in `AirlineCarrier.__init__()` for an empty carrier code, and in `rank_carriers()` for no data or an unknown ranking. `KeyError` in `AirlineCarrier.add_flights()` for missing columns. `stream_flight_chunks()` wraps read or cleaning errors in a `RuntimeError`. 

| 5 | 2+ functional pytest tests | `tests/test_analyzer.py`: carriers are ranked in the correct on-time order; cancelled flights are left out of the delay averages. Run with `python -m pytest`. 

| 6 | Meaningful data I/O | `stream_flight_chunks()` reads the 12 monthly BTS zip files (`data/raw/2025_01.zip` to `2025_12.zip`) with `pd.read_csv(compression="zip", chunksize=...)`. 

| 7 | 2+ loops and 2+ if statements | **Loops:** `stream_flight_chunks()` (each file, then each chunk), `DelayPatterns.add_flights()` (each month, then each carrier), `AirlineCarrier.add_flights()` (each delay cause).   **If statements:** `month_to_season()`, `rank_carriers()`, `AirlineCarrier.on_time_percentage()`, `verify_file_exists()`. 

| 8 | 2+ mutable and 2+ immutable types | **Mutable:** list `NUMERIC_COLUMNS` (`data_loader.py`); dicts `DelayPatterns.carriers` and `monthly_totals`; set per month in `DelayPatterns.month_carriers`. **Immutable:** tuples `DATA_FILES`, `CAUSE_COLUMNS`, `SEASON_ORDER`; string `carrier_code`; int `CHUNK_SIZE`; tuple returned by `AirlineCarrier.summary()`. 

| 9 | `__str__()` and an operator overload | `AirlineCarrier`: `__str__`, `__len__`, `__lt__` (lets `sorted()` order carriers by on-time %). `DelayPatterns`: `__str__`, `__len__`. 

| 10 | Proper Docstrings, header info and comments | Every module opens with a header docstring (module, project, course, authors, description). Every class and function has a docstring, and the code has comments walking through each step. 

| 11 | `__name__` | `data_loader.py`, `airline_carrier.py` and `delay_patterns.py` each have an `if __name__ == "__main__":` demo block. 

### Part 2 (4 required, 5 used)

| Requirement Part 2 | Where it is met |

| 1 | List comprehension | Missing-column checks in `clean_chunk()`, `AirlineCarrier.add_flights()` and `DelayPatterns.add_flights()`; `codes` and `on_time` lists in `plot_carrier_ranking()`. (`AirlineCarrier.monthly_on_time()` also uses a dict comprehension.) 

| 2 | Built-in module | `pathlib` in `data_loader.py` (`Path(...).is_file()` checks each data file); `calendar` in `delay_patterns.py` for month names. 

| 3 | Generator | `stream_flight_chunks()` yields one cleaned data chunk at a time, so the full year (about 7 million rows) is never held in memory. 

| 4 | Lambda | `DelayPatterns.rank_carriers()` uses `sorted(..., key=lambda carrier: ...)` to rank carriers by on-time % or by average delay. 

| 5 | Set operations | `DelayPatterns.carriers_in_all_months()` uses `set.intersection()` to find the airlines that flew in every month. 

## Contributions

- **Cinchan Harikrishna:** repository and environment setup, BTS data download, `data_loader.py` (file checks, chunk generator, cleaning, error handling), and `airline_carrier.py` (`AirlineCarrier` class and airline-name mapping), the Key findings summary table in `main.ipynb` and the full project video.

- **Ryan Grigoletto:** `delay_patterns.py` (`DelayPatterns` class, rankings, trends, delay causes, and charts), the full-year `main.ipynb` workflow, `tests/test_analyzer.py`, and the README setup and requirements documentation.
