import requests
import pandas as pd
import os
from datetime import datetime


# SETTINGS

URL = "https://www.amazon.jobs/en/search.json"

LOCATION = "Singapore"

# Amazon category for Sales / Advertising / Account Management
CATEGORY = "sales-advertising-account-management"

JOBS_PER_REQUEST = 100

headers = {
    "User-Agent": "Mozilla/5.0"
}


# GET JOBS

all_jobs = []

offset = 0

while True:

    print(f"\nRequesting jobs {offset} - {offset + JOBS_PER_REQUEST - 1}...")

    params = {
        "base_query": "",
        "loc_query": LOCATION,
        "offset": offset,
        "result_limit": JOBS_PER_REQUEST,

        # Sales / Advertising / Account Management
        "category[]": CATEGORY,

        # Singapore
        "country[]": "SGP",

        # Full time
        "job_type[]": "Full-Time"
    }

    response = requests.get(
        URL,
        params=params,
        headers=headers
    )

    print("Status:", response.status_code)

    response.raise_for_status()

    data = response.json()

    jobs = data.get("jobs", [])

    print(f"Jobs returned: {len(jobs)}")

    if not jobs:
        break

    all_jobs.extend(jobs)

    # If fewer than 100 were returned,
    # we've reached the final page.
    if len(jobs) < JOBS_PER_REQUEST:
        break

    offset += JOBS_PER_REQUEST


# REMOVE DUPLICATES

unique_jobs = {}

for job in all_jobs:

    job_id = job.get("id")

    if job_id:
        unique_jobs[job_id] = job

    else:
        unique_jobs[str(job)] = job


all_jobs = list(unique_jobs.values())

print(f"\nTotal unique jobs collected: {len(all_jobs)}")


# CREATE DATA

jobs = []

for job in all_jobs:

    title = job.get("title", "")
    location = job.get("location", "")
    category = job.get("category", "")
    team = job.get("business_category", "")

    # STRICT SINGAPORE FILTER

    if "singapore" not in location.lower():
        continue

    jobs.append({
        "Title": title,
        "Location": location,
        "Category": category,
        "Team": team,
        "Job ID": job.get("id"),
        "Posted": job.get("posted_date"),
        "Description": job.get("description", ""),
        "URL": "https://www.amazon.jobs" + job.get("job_path", "")
    })


# DATAFRAME

print(f"Singapore jobs after filtering: {len(jobs)}")

df = pd.DataFrame(jobs)

print("\nFirst jobs:")
print(df[["Title", "Location"]].head(10))

print(f"\nTotal jobs: {len(df)}")


# CREATE RAW FOLDER

os.makedirs("jobs/raw", exist_ok=True)


# CREATE NEW EXCEL FILE

timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

output_file = f"jobs/raw/aws_jobs_{timestamp}.xlsx"

df.to_excel(output_file, index=False)

print(f"\nSaved to:")
print(output_file)