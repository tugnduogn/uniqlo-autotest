# UNIQLO Android login autotests

This project automates the 19 login cases in the supplied CSV (LOGIN_01–LOGIN_19). It tests login validation, successful login, session persistence, logout, navigation, network failure, password visibility, repeated taps, and keyboard Return behavior. Registration and forgot-password test suites are outside this first login feature.

## Setup

In PowerShell, from the project directory:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

If `.env` already exists, keep it and add the login settings listed below. Start the local Appium server in a second PowerShell window:

```powershell
npx appium
```

Keep the Android Emulator open and unlocked. Confirm `adb devices` shows it with state `device`.

## Configure

Fill `.env` with a dedicated registered test account. Only `UNIQLO_USERNAME` and `UNIQLO_PASSWORD` are required to start the suite.

- `UNIQLO_WRONG_PASSWORD`: optional. If omitted, the suite derives an invalid password from the configured password.
- `UNIQLO_CASE_CHANGED_PASSWORD`: optional; defaults to the invalid password above.
- `UNIQLO_EXPECTED_ACCOUNT_NAME`: optional extra assertion after a successful login.
- `UNIQLO_*_TEXT`: optional overrides for UI labels. Defaults match the current Vietnamese app build and use the `email-input` and `password-input` resource IDs.
- `UNIQLO_ENABLE_LOCKOUT_TEST=true`: opt in to `LOGIN_15`, which sends five wrong-password attempts and may temporarily lock the test account. It is skipped by default.

Do not share or commit `.env`. The offline test restores the original network setting in a `finally` block.

## Run login cases

```powershell
pytest -v tests/test_login.py
```

Each test name includes its CSV ID. Failed tests save a screenshot and UI XML under `artifacts\`. The test suite does not create a purchase order.
