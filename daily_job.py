import subprocess
from dotenv import load_dotenv
import sys
import os
import glob
import smtplib
from email.message import EmailMessage
from pathlib import Path
from datetime import datetime

load_dotenv()


# SETTINGS

PROJECT_DIR = Path(__file__).resolve().parent

SCRAPER = PROJECT_DIR / "scraper2.py"
AI_FILTER = PROJECT_DIR / "ai_filter.py"

FILTERED_FOLDER = PROJECT_DIR / "jobs" / "filtered"


# EMAIL SETTINGS

# These come from your environment variables.
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
SEND_TO = os.getenv("SEND_TO")


# RUN A PYTHON SCRIPT

def run_script(script):

    print(f"\nRunning {script.name}...")

    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        raise RuntimeError(
            f"{script.name} failed with exit code {result.returncode}"
        )

    print(f"{script.name} completed successfully.")


# FIND NEWEST FILTERED EXCEL FILE

def find_newest_file():

    files = glob.glob(
        str(FILTERED_FOLDER / "*.xlsx")
    )

    if not files:
        raise FileNotFoundError(
            "No Excel files found in jobs/filtered/"
        )

    newest = max(
        files,
        key=os.path.getmtime
    )

    return Path(newest)


# SEND EMAIL

def send_email(file_path):

    if not EMAIL_ADDRESS:
        raise ValueError("EMAIL_ADDRESS is not set.")

    if not EMAIL_PASSWORD:
        raise ValueError("EMAIL_PASSWORD is not set.")

    if not SEND_TO:
        raise ValueError("SEND_TO is not set.")

    msg = EmailMessage()

    msg["Subject"] = (
        f"AWS Singapore Jobs - "
        f"{datetime.now().strftime('%Y-%m-%d')}"
    )

    msg["From"] = EMAIL_ADDRESS
    msg["To"] = SEND_TO

    msg.set_content(
        f"""Hi,

Your daily AWS Singapore job scraper has finished.

The newest AI-filtered spreadsheet is attached:

{file_path.name}

The scraper and AI filter completed successfully.

"""
    )

    with open(file_path, "rb") as f:

        file_data = f.read()

    msg.add_attachment(
        file_data,
        maintype="application",
        subtype="vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=file_path.name
    )

    print(f"Sending {file_path.name}...")

    # Gmail SMTP
    with smtplib.SMTP_SSL(
        "smtp.gmail.com",
        465
    ) as smtp:

        smtp.login(
            EMAIL_ADDRESS,
            EMAIL_PASSWORD
        )

        smtp.send_message(msg)

    print("Email sent successfully.")


# MAIN

def main():

    print("=" * 60)
    print("DAILY AWS JOB SCRAPER")
    print("=" * 60)

    # 1. Run scraper
    run_script(SCRAPER)

    # 2. Run AI filter
    run_script(AI_FILTER)

    # 3. Find newest filtered spreadsheet
    newest_file = find_newest_file()

    print(f"\nNewest filtered file:")
    print(newest_file)

    # 4. Email it
    send_email(newest_file)

    print("\nDONE.")


if __name__ == "__main__":
    main()


