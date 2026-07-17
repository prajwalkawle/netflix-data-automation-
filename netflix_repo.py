import mysql.connector
import pandas as pd
import os
from datetime import datetime

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.environ.get("MYSQL_PASSWORD"),
    database="prajwal"
)

premium_user = """WITH max_date AS (
    SELECT MAX(Last_Login) AS latest FROM netflix_users
)
SELECT 
    User_ID, Country, Subscription_Type, Watch_Time_Hours, Last_Login,
    DATEDIFF((SELECT latest FROM max_date), Last_Login) AS Days_Inactive
FROM netflix_users
WHERE DATEDIFF((SELECT latest FROM max_date), Last_Login) > 90
  AND Subscription_Type = 'Premium'
ORDER BY Days_Inactive DESC;"""

df = pd.read_sql(premium_user, conn)


country_summary = df.groupby("Country").agg(
    inactive_users=("User_ID", "count"),
    avg_watch_time=("Watch_Time_Hours", "mean")
)

now = datetime.now().strftime("%Y-%m-%d_%H%M")

filename = (f"netflix_report_{now}.xlsx")

with pd.ExcelWriter(filename) as writer:
    df.to_excel(writer, sheet_name="Inactive Users", index=False)
    country_summary.to_excel(writer, sheet_name="Country Summary", index=True)