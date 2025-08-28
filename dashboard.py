import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
from agents import generate_sql_from_nl, suggest_chart_type
from snowflake_utils import run_sql  # Executes Snowflake queries

# ------------------------------
# ✅ Helper function to pick X and Y columns
# ------------------------------
def get_x_y_columns(df):
    if len(df.columns) >= 2:
        return df.columns[0], df.columns[1]
    return None, None

# ------------------------------
# ✅ Streamlit UI
# ------------------------------
st.set_page_config(page_title="Automated BI Dashboard", layout="wide")
st.title("📊 Automated BI Dashboard (Gemini + Snowflake)")

st.markdown("""
**Features:**
- Ask **questions in plain English** (e.g., *Top 5 products by sales*)
- Gemini converts query → SQL
- Fetches data from **Snowflake**
- Visualizes results as charts
""")

user_query = st.text_input("💬 Ask a question (e.g., Top 5 products by sales)")

if st.button("Generate & Visualize"):
    if not user_query.strip():
        st.warning("Please enter a query.")
    else:
        try:
            # ✅ Step 1: Generate SQL
            sql = generate_sql_from_nl(user_query)
            st.subheader("Generated SQL:")
            st.code(sql, language="sql")

            # ✅ Step 2: Execute query
            df = run_sql(sql)

            if df.empty:
                st.warning("No data returned for this query.")
            else:
                st.subheader("Query Results:")
                st.dataframe(df)

                # ✅ Step 3: Suggest chart type using Gemini
                chart_type = suggest_chart_type(user_query, df)
                st.write(f"**Suggested chart type:** {chart_type}")

                x_col, y_col = get_x_y_columns(df)
                if not x_col or not y_col:
                    st.warning("Not enough columns to create a chart.")
                else:
                    fig, ax = plt.subplots(figsize=(8, 5))

                    if chart_type == "bar":
                        ax.bar(df[x_col].astype(str), df[y_col])
                        ax.set_xlabel(x_col)
                        ax.set_ylabel(y_col)
                        ax.set_title(user_query)
                        plt.xticks(rotation=45)

                    elif chart_type == "line":
                        ax.plot(df[x_col], df[y_col], marker='o')
                        ax.set_xlabel(x_col)
                        ax.set_ylabel(y_col)
                        ax.set_title(user_query)

                    elif chart_type == "pie" and len(df) <= 10:
                        ax.pie(df[y_col], labels=df[x_col].astype(str), autopct='%1.1f%%')
                        ax.set_title(user_query)

                    else:
                        ax.bar(df[x_col].astype(str), df[y_col])
                        ax.set_xlabel(x_col)
                        ax.set_ylabel(y_col)
                        ax.set_title(user_query)

                    st.pyplot(fig)

        except Exception as e:
            st.error(f"Error: {e}")
