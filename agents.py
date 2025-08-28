# from langchain_experimental.agents import create_pandas_dataframe_agent
import google.generativeai as genai  # ✅ correct for new versions

import os


genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = genai.GenerativeModel("gemini-1.5-flash")

# ------------------------------
# ✅ Generate SQL from natural language
# ------------------------------
def generate_sql_from_nl(user_query):
    prompt = f"""
You are an expert SQL generator for Snowflake.
Convert this natural language query into a valid Snowflake SQL query:
"{user_query}"

Rules:
- Only return the SQL query, nothing else.
- Ensure it's a SELECT query.
- Use tables: fact_order, dim_product, dim_customer.
- Columns available:
    fact_order: order_id, order_created_atcustomer_id, product_id, total_line_amount
    dim_product: product_id, product_title, vendor
    dim_customer: customer_id, first_name, last_name
"""
    response = model.generate_content(prompt)
    sql = response.text.strip()
    if sql.startswith("```sql"):
        sql = sql.replace("```sql", "").replace("```", "").strip()
    return sql

# ------------------------------
# ✅ Suggest best chart type
# ------------------------------
def suggest_chart_type(user_query, df):
    prompt = f"""
You are a data visualization expert.
User query: "{user_query}"
Data columns: {list(df.columns)}
First 5 rows: {df.head().to_dict()}

Suggest the best chart type (bar, line, pie) for this data and return ONLY one word.
Options: bar, line, pie.
"""
    response = model.generate_content(prompt)
    return response.text.strip().lower()