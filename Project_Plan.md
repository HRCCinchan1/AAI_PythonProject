# Team Plan — Flight Delay and Airline Carrier Performance Analyzer

**Course:** AAI 551 · **Team:** Cinchan Harikrishna & Ryan Grigoletto · **Due:** Wednesday, Dec 16 (we submit Dec 15)

> Internal working notes for the team. **Delete this file before submitting** — the grader only needs README.md and the project files.

---

## Part A — Get the project running on your computer

Do these once. Mac and Windows commands are shown separately.

### 1. Accept the GitHub invite
Check your email (or github.com → notifications) for the collaborator invite to the repo and click **Accept**. You can't push until you do.

### 2. Install the tools (skip any you already have)
- **Python 3.12** — https://www.python.org/downloads/
  - Windows: during install, check **"Add Python to PATH"**.
- **Git** — https://git-scm.com/downloads (Mac usually has it already; check with `git --version`)
- **VS Code** — https://code.visualstudio.com/ with the **Python** and **Jupyter** extensions

### 3. Set your Git name and email
Use the **same email as your GitHub account** — otherwise your commits won't count toward the required 5.
```
git config --global user.name "Your Name"
git config --global user.email "your-github-email@example.com"
```

### 4. Clone the repository
Open Terminal (Mac) or Command Prompt (Windows), go to the folder where you keep code, then:
```
git clone https://github.com/<repo-owner>/AAI_PythonProject.git
cd AAI_PythonProject
```

### 5. Create and activate the virtual environment
**Mac**
```
python3.12 -m venv .venv
source .venv/bin/activate
```
**Windows**
```
py -3.12 -m venv .venv
.venv\Scripts\activate
```
Your prompt should now start with `(.venv)`.
If it starts with `(base)` instead, run `conda deactivate` first, then activate again.

### 6. Install the libraries
```
pip install -r requirements.txt
```

### 7. Register the Jupyter kernel
```
python -m ipykernel install --user --name aai_pythonproject --display-name "Python 3.12 (AAI_PythonProject)"
```

### 8. Open the project in VS Code
1. **File → Open Folder** → select `AAI_PythonProject`.
2. Open `main.ipynb`.
3. Click **Select Kernel** (top right) → choose **Python 3.12 (AAI_PythonProject)**.

### 9. Check that the data loads
With `(.venv)` active, run:
```
python -c "import pandas as pd; df = pd.read_csv('data/raw/2025_01.zip', low_memory=False); print(df.shape)"
```
Expected output: `(539747, 31)`

If you see that, you're fully set up.

---

## Part B — Daily workflow

Every time you work on the project:

1. **Open Terminal in the project folder and activate the venv**
   - Mac: `source .venv/bin/activate`
   - Windows: `.venv\Scripts\activate`
2. **Get the latest changes first**
   ```
   git pull
   ```
3. Work on **your own files** (see ownership below).
4. **Commit small, meaningful pieces** as you go:
   ```
   git add <file-you-changed>
   git commit -m "Short description of what you did"
   git push
   ```

### Commit rules
- **Each of us needs at least 5 meaningful commits** — code logic, tests, data handling, debugging, or documentation. Formatting/renaming-only commits don't count.
- Good message examples: `Add chunk generator for BTS data`, `Add on-time percentage method to AirlineCarrier`, `Add pytest for cancelled-flight exclusion`.
- **Don't edit `main.ipynb` at the same time** — notebook merge conflicts are painful. Text each other before touching it.
- If `git push` is rejected, run `git pull` first, then push again.

---

## Part C — What's done

- GitHub repo, folder structure, `.gitignore`
- Python 3.12 venv + Jupyter kernel `Python 3.12 (AAI_PythonProject)`
- All 12 months of 2025 BTS data in `data/raw/` (`2025_01.zip` – `2025_12.zip`)
  - Each zip can be read directly with pandas — no unzipping needed
  - January = 539,747 rows, 31 columns
- README: environment, data source, setup instructions

---

## Part D — Data reference

**Source:** U.S. Bureau of Transportation Statistics (TranStats), Reporting Carrier On-Time Performance, Jan–Dec 2025.

**Use these exact column names in code** (they differ from the labels on the BTS website):

| Meaning | Column |
|---|---|
| Year / Quarter / Month | `YEAR`, `QUARTER`, `MONTH` |
| Day of month / Day of week | `DAY_OF_MONTH`, `DAY_OF_WEEK` |
| Flight date | `FL_DATE` |
| Airline code | `OP_UNIQUE_CARRIER` |
| Origin airport / city / state | `ORIGIN`, `ORIGIN_CITY_NAME`, `ORIGIN_STATE_ABR` |
| Destination airport / city / state | `DEST`, `DEST_CITY_NAME`, `DEST_STATE_ABR` |
| Scheduled / actual departure | `CRS_DEP_TIME`, `DEP_TIME` |
| Departure delay (min) / delayed 15+ (1 = yes) | `DEP_DELAY`, `DEP_DEL15` |
| Departure hour block | `DEP_TIME_BLK` |
| Scheduled / actual arrival | `CRS_ARR_TIME`, `ARR_TIME` |
| Arrival delay (min) / delayed 15+ (1 = yes) | `ARR_DELAY`, `ARR_DEL15` |
| Cancelled (1 = yes) / reason code | `CANCELLED`, `CANCELLATION_CODE` |
| Diverted (1 = yes) | `DIVERTED` |
| Distance (miles) | `DISTANCE` |
| Delay causes (min) | `CARRIER_DELAY`, `WEATHER_DELAY`, `NAS_DELAY`, `SECURITY_DELAY`, `LATE_AIRCRAFT_DELAY` |

Notes:
- Cancelled flights have blank delay values — this is normal; they should be excluded from delay averages.
- Delay-cause columns are only filled for flights delayed 15+ minutes.

---

## Part E — Who owns what

| File | Owner | What goes in it |
|---|---|---|
| `data_loader.py` | Cinchan | File-exists check (`os`/`pathlib`), chunk generator (`yield`), cleaning, exception handling |
| `airline_carrier.py` | Cinchan | `AirlineCarrier` class — one airline's flights and stats, `__str__` + one operator overload |
| `delay_patterns.py` | Ryan | `DelayPatterns` class — holds `AirlineCarrier` objects (composition), rankings, seasonal/cause analysis, matplotlib charts |
| `main.ipynb` | Both | Runs the full program (coordinate edits) |
| `tests/test_analyzer.py` | Both | 2+ pytest tests |
| `README.md` | Both | Final documentation |
| Video | Both | 3–4 min pitch + live demo |

Every `.py` file needs: a header docstring at the top, docstrings for every class/function, meaningful comments, and an `if __name__ == "__main__":` block.

---

## Part F — Schedule

| Date | Task | Who |
|---|---|---|
| Now – Dec 6 | Start `DelayPatterns` class + charts | Ryan |
| Dec 7 | Start `data_loader.py` | Cinchan |
| Dec 8–9 | Finish `data_loader.py`; build `AirlineCarrier` class | Cinchan |
| Dec 10–11 | Finish `DelayPatterns`: ranking with `sorted()` + `lambda`, seasonal & cause analysis, charts | Ryan (+ Cinchan) |
| Dec 12 | Connect everything in `main.ipynb`; write 2+ pytest tests; run `python -m pytest` | Both |
| Dec 13 | Finish README; clone into a fresh folder and follow README exactly to test | Both |
| Dec 14 | Record video (1–2 min pitch + 2 min live demo, **no slides/screenshots**); upload to YouTube as **Unlisted**; add link to README | Both |
| Dec 15 | Final checklist (below) → one of us submits the repo link on Canvas | Both |
| Dec 16 | Deadline — buffer only | — |

---

## Part G — Requirements checklist

### Part 1 — all 10 required
- [ ] 2 meaningful classes with a relationship — composition: `DelayPatterns` holds `AirlineCarrier` objects
- [ ] 2+ meaningful functions
- [ ] 2+ advanced libraries used meaningfully — pandas, numpy, matplotlib
- [ ] 2+ distinct exception cases (e.g. missing file, non-numeric/bad data)
- [ ] 2+ functional pytest tests (e.g. cancelled flights excluded from averages; ranking order is correct)
- [ ] Meaningful data I/O — reading the BTS zips
- [ ] 2+ loops and 2+ if statements
- [ ] 2+ mutable types (list, dict, set) and 2+ immutable types (number, string, tuple)
- [ ] `__str__()` + at least one operator overload (`__len__`, `__lt__`, `__eq__`, …)
- [ ] Docstrings, header info, and comments for every module, class, and function
- [ ] `__name__` — `if __name__ == "__main__":` in modules

### Part 2 — need 4 (doing 5 as a buffer)
- [ ] List comprehension
- [ ] Built-in module — `os` / `pathlib` for file checks
- [ ] Generator — yields one data chunk at a time
- [ ] Lambda — with `sorted()` to rank carriers by on-time %
- [ ] Bonus: set operations (e.g. carriers present in all 12 months)

### Final submission checklist (Dec 15)
- [ ] Repo is **public**
- [ ] `main.ipynb` runs top to bottom with no errors (Restart → Run All)
- [ ] `python -m pytest` passes
- [ ] README has: title, description, file structure, dependencies + kernel, Windows & Mac setup, step-by-step run instructions, Part 1 & Part 2 mapping, data source, names/emails/Stevens IDs, contributions, video link
- [ ] YouTube video is **Unlisted** and the link works in a private/incognito window
- [ ] Both of us have **5+ meaningful commits** (check: `git shortlog -sn`)
- [ ] Tested from a fresh clone following the README exactly
- [ ] This `TEAM_PLAN.md` file deleted
- [ ] Repo link submitted on Canvas (one submission for the group)
