# AutoGuard – Smart Subscription & Auto-Pay Tracker

A complete starter project using Flask, SQLite, vanilla JavaScript, Chart.js and optional Groq AI.

## Features
- Add, view and delete recurring subscriptions.
- SQLite database persists your data locally.
- Dashboard totals and category chart.
- Three rule-based agents: Subscription Monitoring, Spending Analysis and Financial Recommendation.
- Optional Groq-powered chatbot using your own API key.
- Responsive dashboard with animated 3D-style cards and background effects.

## Run in VS Code (Windows PowerShell)

1. Extract this ZIP and open the extracted `AutoGuard_Full_Project` folder in VS Code.
2. Create a virtual environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again.
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to a new file named `.env`.
5. Put your NEW Groq API key only in `.env`. Never put a real key in `.env.example` or GitHub.
6. Start the app:
   ```powershell
   python app.py
   ```
7. Open http://127.0.0.1:5000

## Important API key security
A Groq key previously exposed in a screenshot or Git commit must be revoked in the Groq console. Generate a new key. Keep `.env` private; `.gitignore` already excludes it.

## Notes
- The app works without Groq for subscription management, charts and the three basic agents. The chatbot falls back to a simple local response.
- Charts use Chart.js from a CDN, so the chart needs an internet connection.
- The spending agent currently reports the sum of listed amounts and explicitly warns that different billing cycles are not normalized.
- This is a learning/demo project, not a bank integration. It does not access bank accounts or cancel payments.
