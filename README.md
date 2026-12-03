# AAI_PythonProject
Python class project

# Stuent IDs:
Cinchan Harikrishna ()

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
   git clone https://github.com/<your-username>/AAI_PythonProject.git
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
   git clone https://github.com/<your-username>/AAI_PythonProject.git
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