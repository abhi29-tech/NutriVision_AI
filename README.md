# NutriVision AI

Personalised nutrition and diet management educational prototype for Indian food.

## Run the current app

From PowerShell in the repository, run the app with the existing virtual environment:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app/main.py
```

Open the local URL printed by Streamlit. Stop the app with `Ctrl+C`.

## Run tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## SQLite data and password reset

Stage 2 stores accounts and health profiles in `nutrivision.db` in the project root. The database and journal files are ignored by Git. The app initializes the database at startup and stores only salted PBKDF2-SHA256 password hashes.

An administrator can reset a password without using email:

```powershell
.\.venv\Scripts\python.exe scripts/reset_password.py user@example.com
```

The password is entered through a hidden prompt and is not written to application logs or the command line.

## Current implementation status

Stage 1 provides the Streamlit app shell, shared design components, typed service contracts, and provider-status reporting. Current persistence:

- Authentication persists in SQLite; passwords are stored as salted PBKDF2-SHA256 hashes.
- Health profiles persist in SQLite.
- Meal logs and activity use temporary session-scoped providers (`src/services/temp/log.py` and `src/services/temp/activity.py`).
- Nutrition lookup and food recognition providers are not connected yet.
- Daily plan persistence is not implemented yet.

Member 1–3 model, health, nutrition, and recommendation providers are not connected. No nutrition fixtures or class labels have been copied into this repository. Until approved verified data and providers are integrated, nutrition lookups are empty, model predictions are unavailable, and health/recommendation calls report explicit provider errors. Temporary session data is not saved after the app restarts.

See [docs/INTEGRATION_STATUS.md](docs/INTEGRATION_STATUS.md) for provider states and integration steps. This application is an educational prototype; values are estimates, not medical or dietary advice.