# snowflake_utils.py
import os
import pandas as pd
import snowflake.connector
from dotenv import load_dotenv

load_dotenv()

SF_CONFIG = {
    "user": os.getenv("SNOWFLAKE_USER"),
    "password": os.getenv("SNOWFLAKE_PASSWORD"),
    "account": os.getenv("SNOWFLAKE_ACCOUNT"),
    "warehouse": os.getenv("SNOWFLAKE_WAREHOUSE"),
    "database": os.getenv("SNOWFLAKE_DATABASE"),
    "schema": os.getenv("SNOWFLAKE_SCHEMA") or "PUBLIC",
}

def get_conn():
    """Return a new Snowflake connection."""
    conn = snowflake.connector.connect(
        user=SF_CONFIG["user"],
        password=SF_CONFIG["password"],
        account=SF_CONFIG["account"],
        warehouse=SF_CONFIG["warehouse"],
        database=SF_CONFIG["database"],
        schema=SF_CONFIG["schema"],
    )
    return conn

def run_sql(sql: str, params=None) -> pd.DataFrame:
    """
    Execute a SQL SELECT and return a pandas DataFrame.
    Raises ValueError if SQL doesn't start with SELECT.
    """
    sql_clean = sql.strip().lstrip("`").rstrip("`").strip()
    # Basic safety: only allow SELECT queries in agent path
    if not sql_clean.lower().startswith("select"):
        raise ValueError("Only SELECT queries are allowed by this agent.")
    conn = get_conn()
    try:
        # use pandas read_sql for convenience
        df = pd.read_sql(sql_clean, conn)
    finally:
        conn.close()
    return df
