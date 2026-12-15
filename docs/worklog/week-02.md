# WEEK 2 DETAILED WORKLOG

### ROLE: Solo - all roles (design, development, reporting)

- **Member:** Hà Duy Anh - 24110072
- **Course:** Cloud Computing, 2026 - 2027
- **Supervisor:** Huỳnh Xuân Phụng
- **Project:** Stock Market Data Lake
- **Total actual time:** **2.5 hours** (requirement: at least 8.0 hours; in progress)
- **Repository:** PhemieIris/stock-data-lake (branch: main)

---

## DETAILED SESSION LOG

|            Date             |   Time slot   |  Hours   | Detailed tasks                      | Output / Evidence                                                                         |
| :-------------------------: | :-----------: | :------: | :---------------------------------- | :---------------------------------------------------------------------------------------- |
| **15/12/2026**<br>(Tuesday) | 14:30 - 17:00 |   2.5h   | - Implemented `local/indicators.py` (pandas) to compute SMA20, SMA50, RSI14 (Wilder), EMA12, EMA26, MACD, signal, and histogram from raw JSON Lines price files and export reference CSVs and charts.<br>- Added `matplotlib` dependency in `pyproject.toml` (`uv.lock`) and updated `.gitignore` (`data/`).<br>- Ran `local/indicators.py` on collected data and saved sample CSVs and indicator charts for all 5 tickers (`AAPL`, `AMZN`, `GOOGL`, `MSFT`, `TSLA`) under `docs/evidence/indicators/`.<br>- Fixed documentation and evidence issues from Week 1 review: renamed duplicate `.png.png` S3 foundation screenshots (`20261210-lab-audit-clean.png`, `20261210-lab-budget-end.png`), fixed duplicated `evidence/evidence/` path in `docs/04-data-source.md`, removed stray `[wait]` and split stretch items in `docs/01-roadmap.md`, and updated Week 1 plan links and layout in `README.md`. | `local/indicators.py`, `pyproject.toml`, `uv.lock`, `.gitignore`, `docs/evidence/indicators/*`, `docs/evidence/20261210-lab-audit-clean.png`, `docs/evidence/20261210-lab-budget-end.png`, `docs/01-roadmap.md`, `docs/04-data-source.md`, `README.md`<br>Commit: `<pending>` |
| **DD/MM/YYYY**<br>(Weekday) | HH:MM - HH:MM |   0.0h   | - Task 1.<br>- Task 2.              | File or document path<br>Commit: `<short hash>`                                           |
| **DD/MM/YYYY**<br>(Weekday) | HH:MM - HH:MM |   0.0h   | - Task 1.<br>- Task 2.              | File or document path<br>Commit: `<short hash>`                                           |
| **DD/MM/YYYY**<br>(Weekday) | HH:MM - HH:MM |   0.0h   | - Task 1.<br>- Task 2.              | File or document path<br>Commit: `<short hash>`                                           |
|                             |               | **2.5h** | **Total**                           |                                                                                           |

---

## RESULT ASSESSMENT AND SELF-REVIEW

- **Progress:** <percentage or summary of weekly goals achieved and total hours>.
- **Difficulties solved:** <problem, cause and how it was solved>.
- **AI-assisted parts:** <tool, what it helped with, which files, what you reviewed or changed>.
- **Spending this week:** <amount shown in the Learner Lab panel, or "none">.
- **Plan for next week (Week N+1):** <planned tasks>.
