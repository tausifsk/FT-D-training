import pandas as pd
import psycopg2
import requests
from io import StringIO
from datetime import datetime
import os
import logging
import date

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Database connection
conn = psycopg2.connect(
    host=os.getenv("POSTGRES_HOST"),
    database=os.getenv("POSTGRES_DB"),
    user=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD")
)
cursor = conn.cursor()

# CSV File URLs
csv_urls = [
    "https://raw.github.siemens.cloud/copilot-ops/github-copilot-seats-json/main/copilot-adoption-metrics/copilot-adoption-metrics-2025/copilot-adoption-metrics-2025-monthly-users.csv",
    "https://raw.github.siemens.cloud/copilot-ops/github-copilot-seats-json/main/copilot-adoption-metrics/copilot-adoption-metrics-2024/copilot-adoption-metrics-2024-monthly-users.csv"
]
github_token = os.getenv("GITHUB_TOKEN")
headers = {"Authorization": f"Bearer {github_token}"}

for csv_url in csv_urls:
    # Fetch CSV data with authentication
    logging.debug(f"Fetching CSV data from {csv_url} with headers {headers}")
    response = requests.get(csv_url, headers=headers)
    if response.status_code == 200:
        logging.debug("CSV data fetched successfully")
        csv_data = StringIO(response.text)
        df = pd.read_csv(csv_data)

        # Iterate through rows and upsert records
        for _, row in df.iterrows():
            cursor.execute("""
                INSERT INTO copilot_adoption_metrics_monthly (date, department, total_users, active_on_date, never_active, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (date, department)
                DO UPDATE SET 
                    total_users = EXCLUDED.total_users,
                    active_on_date = EXCLUDED.active_on_date,
                    never_active = EXCLUDED.never_active,
                    updated_at = NOW();
            """, (row["date"], row["department"], row["totalUsers"], row["activeOnDate"], row["neverActive"], datetime.now()))

        conn.commit()
        logging.info(f"Data from {csv_url} updated successfully!")
    else:
        logging.error(f"Failed to fetch CSV from {csv_url}, Status Code: {response.status_code}")
        logging.debug(f"Response content: {response.text}")

# CSV File URLs for weekly data
weekly_csv_urls = [
    "https://raw.github.siemens.cloud/copilot-ops/github-copilot-seats-json/main/copilot-adoption-metrics/copilot-adoption-metrics-2025/copilot-adoption-metrics-2025-weekly-users.csv",
    "https://raw.github.siemens.cloud/copilot-ops/github-copilot-seats-json/main/copilot-adoption-metrics/copilot-adoption-metrics-2024/copilot-adoption-metrics-2024-weekly-users.csv"
]

# Process weekly CSV URLs
for csv_url in weekly_csv_urls:
    # Fetch CSV data with authentication
    logging.debug(f"Fetching CSV data from {csv_url} with headers {headers}")
    response = requests.get(csv_url, headers=headers)
    if response.status_code == 200:
        logging.debug("CSV data fetched successfully")
        csv_data = StringIO(response.text)
        df = pd.read_csv(csv_data)

        # Iterate through rows and upsert records into weekly table
        for _, row in df.iterrows():
            cursor.execute("""
                INSERT INTO copilot_adoption_metrics_weekly (date, department, total_users, active_on_date, never_active, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (date, department)
                DO UPDATE SET 
                    total_users = EXCLUDED.total_users,
                    active_on_date = EXCLUDED.active_on_date,
                    never_active = EXCLUDED.never_active,
                    updated_at = NOW();
            """, (row["date"], row["department"], row["totalUsers"], row["activeOnDate"], row["neverActive"], datetime.now()))

        conn.commit()
        logging.info(f"Data from {csv_url} updated successfully!")
    else:
        logging.error(f"Failed to fetch CSV from {csv_url}, Status Code: {response.status_code}")
        logging.debug(f"Response content: {response.text}")

cursor.close()
conn.close()
