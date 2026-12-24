# ITACHI

A lightweight personal task assistant. Your data stays on your computer.

## Features (v0.7)
- Video pipeline with sponsors and invoices; late videos and unpaid invoices show in the briefing
- "Hey Itachi" wake phrase (Windows, off by default); records 6 seconds and sends them to Google
- Phone view: read-only briefing over your own Wi-Fi. It is unencrypted HTTP, so use trusted networks only
- Tasks with due dates and priorities
- Daily briefing: overdue, today, coming up
- Optional daily reminder (while the app is open)
- AI chat using your own Gemini API key
- Push-to-talk voice on Windows: click Talk, speak, click Stop. The recording is sent to Google; the reply is read aloud

No extra packages needed. Tasks work without an account.

## AI chat
Create a key in Google AI Studio (Google requires you to be 18 or older), click **Ask AI** and paste it. The key is saved unencrypted in the data folder. Chat messages go to Google, and free-tier content may be used to improve its products, so do not send private information.

## Run
1. Install Python 3 from python.org (on Windows, keep "tcl/tk" selected).
2. Download this project and run `python itachi.py`.

On Linux you may need the `python3-tk` package.

Data is saved in `%APPDATA%\itachi` (Windows) or `~/.local/share/itachi`.

## Android (experimental)
On GitHub open **Actions > Build Android APK > Run workflow**. When it finishes, download `itachi-apk`, unzip it, copy the `.apk` to your phone and allow installs from unknown sources. It has tasks, briefing and AI chat; no voice yet. Unsigned debug build, not for the Play Store.

## Check your PC
Double-click `check.bat`. To start the app, double-click `run.bat`.

## Test
`python -m unittest`

## Roadmap (not built yet)
Cloud node, Gmail and Calendar, on-request screen help.
