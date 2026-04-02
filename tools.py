from tavily import TavilyClient
import pandas as pd
import plotly.express as px
import os
from config import get_llm
from db import fetch_data

llm = get_llm()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


# -------------------------------
# NEWS TOOL
# -------------------------------
def news_tool(query: str):
    result = tavily.search(query=query)

    articles = []
    for item in result["results"][:5]:
        articles.append({
            "title": item.get("title"),
            "summary": item.get("content")
        })

    return articles


# -------------------------------
# DATA TOOL (Mongo + Pandas)
# -------------------------------
def generate_data_intent(user_query: str) -> str:
    prompt = f"""
You are an expert data analytics assistant.

The MongoDB collection contains sales data with fields:
id
order_id
customer_name
email
product
category
price
quantity
total_amount
date

Classify the user query into ONE of these intents:
- COUNT
- TOTAL
- AVERAGE
- TOP_CUSTOMERS
- SHOW_DATA

Return only one word.

User query: {user_query}
"""

    response = llm.invoke(prompt)
    return response.content.strip().upper()


def data_tool(user_query: str):
    intent = generate_data_intent(user_query)

    print(f"DATA INTENT -> {intent}")

    df = fetch_data()

    if df.empty:
        return {"message": "No sales data found"}

    if intent == "COUNT":
        return {"customer_count": df["customer_name"].nunique()}

    elif intent == "TOTAL":
        return {"total_sales": round(df["total_amount"].sum(), 2)}

    elif intent == "AVERAGE":
        return {"average_sales": round(df["total_amount"].mean(), 2)}

    elif intent == "TOP_CUSTOMERS":
        result = (
            df.groupby("customer_name")["total_amount"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
            .reset_index()
        )

        return result.to_dict(orient="records")

    else:
        return df.head(10).to_dict(orient="records")


# -------------------------------
# PLOT TOOL
# -------------------------------
def plot_tool(user_query: str):
    df = fetch_data()

    if df.empty:
        return {"message": "No data available for plotting"}

    query = user_query.lower()

    # Plot by date
    if "month" in query or "trend" in query or "date" in query:
        plot_df = (
            df.groupby("date")["total_amount"]
            .sum()
            .reset_index()
        )

        fig = px.line(
            plot_df,
            x="date",
            y="total_amount",
            title="Sales Trend"
        )

    # Plot by category
    elif "category" in query:
        plot_df = (
            df.groupby("category")["total_amount"]
            .sum()
            .reset_index()
        )

        fig = px.bar(
            plot_df,
            x="category",
            y="total_amount",
            title="Category-wise Sales"
        )

    # Default plot
    else:
        plot_df = (
            df.groupby("product")["total_amount"]
            .sum()
            .reset_index()
            .head(10)
        )

        fig = px.bar(
            plot_df,
            x="product",
            y="total_amount",
            title="Top Product Sales"
        )

    return fig