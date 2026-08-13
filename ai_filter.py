import os
import glob
import json
from datetime import datetime

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI


# LOAD API KEY

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise RuntimeError("OPENAI_API_KEY was not found in .env")

client = OpenAI(api_key=api_key)



# FIND NEWEST RAW EXCEL FILE


files = glob.glob("jobs/raw/aws_jobs_*.xlsx")

if not files:
    raise FileNotFoundError(
        "No AWS job Excel files found in jobs/raw/"
    )

latest_file = max(files, key=os.path.getmtime)

print(f"Using file: {latest_file}")


# READ RAW JOBS

df = pd.read_excel(latest_file)

print(f"Found {len(df)} jobs.")


# AI ANALYSIS FUNCTION


def analyze_job(title, description):

    prompt = f"""
You are an expert recruiter analyzing an Amazon Web Services job.

Determine whether this role is BOTH:

1. Senior-level
2. Sales/commercial

Do NOT simply look for the words "senior" or "sales".

Read the actual responsibilities and requirements.

A role can be senior even if the word "senior" is not in the title.

Consider seniority based on:

- Strategic responsibility
- Leadership
- Ownership of important business areas
- Senior stakeholder management
- Significant experience requirements
- Managing important accounts
- Leading teams or programs
- High level decision-making

Consider sales/commercial responsibility based on:

- Selling products or services
- Revenue responsibility
- Sales targets or quotas
- Account management
- Business development
- Customer acquisition
- Sales pipeline
- Commercial strategy
- Strategic customer relationships
- Revenue growth

Do NOT classify a role as sales merely because it works
with a sales team.

JOB TITLE:
{title}

JOB DESCRIPTION:
{description}

Return ONLY valid JSON in this exact format:

{{
    "senior_score": 0,
    "sales_score": 0,
    "relevant": false,
    "reason": ""
}}

Scores must be between 0 and 100.

Set relevant to true ONLY when both:
- senior_score >= 70
- sales_score >= 70
"""

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt
    )

    return json.loads(response.output_text)



# ANALYZE JOBS

filtered_jobs = []

for index, job in df.iterrows():

    title = str(job.get("Title", ""))
    description = str(job.get("Description", ""))

    print(f"\nAnalyzing: {title}")

    try:

        result = analyze_job(title, description)

        senior_score = result.get("senior_score", 0)
        sales_score = result.get("sales_score", 0)
        relevant = result.get("relevant", False)
        reason = result.get("reason", "")

        print(f"Senior score: {senior_score}")
        print(f"Sales score: {sales_score}")
        print(f"Relevant: {relevant}")

        # Only keep jobs that pass BOTH criteria
        if relevant:

            job_data = job.to_dict()

            job_data["Senior Score"] = senior_score
            job_data["Sales Score"] = sales_score
            job_data["AI Reason"] = reason

            filtered_jobs.append(job_data)

    except Exception as e:

        print(f"AI error for {title}: {e}")



# CREATE FILTERED DATAFRAME


filtered_df = pd.DataFrame(filtered_jobs)

print(f"\nFound {len(filtered_df)} relevant jobs.")



# CREATE FILTERED FOLDER


os.makedirs("jobs/filtered", exist_ok=True)



# CREATE NEW EXCEL FILE


timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

output_file = (
    f"jobs/filtered/"
    f"senior_sales_{timestamp}.xlsx"
)

filtered_df.to_excel(output_file, index=False)

print(f"\nSaved filtered results to:")
print(output_file)