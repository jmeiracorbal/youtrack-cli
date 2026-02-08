# youtrack-cli

[![Python 3.14+](https://img.shields.io/badge/python-3.14+-blue.svg)](https://www.python.org/downloads/)
[![version](https://img.shields.io/badge/version-0.1.0-blue.svg)](https://github.com)
[![powered by uv](https://img.shields.io/badge/powered%20by-uv-FFD43B.svg)](https://docs.astral.sh/uv/)
[![YouTrack](https://img.shields.io/badge/YouTrack-CLI-8B5CF6.svg)](https://www.jetbrains.com/youtrack/)

CLI for YouTrack: list projects, timesheet, assigned tasks, log hours and export to Excel.

**Documentación en español:** [docs/README.es.md](docs/README.es.md)

## Requirements

- Python ≥ 3.14
- YouTrack instance and a [permanent token](https://www.jetbrains.com/help/youtrack/standalone/Manage-Permanent-Token.html)

## Setup

1. Install with [uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

2. Copy `.env.example` to `.env` and set:

   - `YOUTRACK_BASE_URL` — e.g. `https://your-company.youtrack.cloud`
   - `YOUTRACK_TOKEN` — your permanent token

## Usage

Run without arguments for the interactive menu:

```bash
uv run youtrack-cli
```

Or run commands directly:

```bash
uv run youtrack-cli projects
uv run youtrack-cli timesheet --start 2026-02-01 --end 2026-02-07 --group-by week
uv run youtrack-cli tareas
```

### Menu options

1. **List projects** — All YouTrack projects (id, name, short name).
2. **List hours (timesheet)** — Work items in a date range, grouped by day/week/month.
3. **List my tasks** — Your assigned issues (by last update); choose one to log hours or view its hours.
4. **Export to Excel** — Export all your tasks, or timesheet data for a date range.

### Date rules

- End date must not be before start date (error if it is).
- If end date is after today, a message is shown and today is used as the end date.

### Export file path

- You can enter a path without the `.xlsx` extension; `.xlsx` is added when saving.
