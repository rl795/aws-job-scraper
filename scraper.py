import requests
import pandas as pd
from datetime import datetime
import os

url = "https://www.amazon.jobs/en/search.json"

LOCATION = "Singapore"

KEYWORDS = []

params = {
    "base_query": "",
    "loc_query": "Singapore",
    "offset": 0,
    "result_limit": 100
}

headers = {
    "User-Agent": "Mozilla/5.0"
}

response = requests.get(url, params=params, headers=headers)

print("Status:", response.status_code)

response.raise_for_status()

#convert the response to JSON FIRST
data = response.json()

print("Number of jobs returned:", len(data.get("jobs", [])))

jobs = []

for job in data.get("jobs", []):

    title = job.get("title", "")
    location = job.get("location", "")
    category = job.get("category", "")
    team = job.get("business_category", "")

    # Location filter
    if LOCATION.lower() not in location.lower():
        continue

    # Keyword filter
    text = f"{title} {category} {team}".lower()

    if not all(keyword.lower() in text for keyword in KEYWORDS):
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

df = pd.DataFrame(jobs)

print(df.head())
print(f"\nFound {len(df)} jobs.")

# This replaces the previous Excel file
#df.to_excel("aws_jobs.xlsx", index=False)
#print("Saved aws_jobs.xlsx")

#creates new excel sheet everytime run
#timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
#filename = f"aws_jobs_{timestamp}.xlsx"
#df.to_excel(filename, index=False)
#print(f"Saved {filename}")


os.makedirs("jobs/raw", exist_ok=True)
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
filename = f"jobs/raw/aws_jobs_{timestamp}.xlsx"
df.to_excel(filename, index=False)
print(f"Saved {filename}")