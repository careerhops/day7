from config import get_llm
from tools import news_tool, data_tool, plot_tool
llm = get_llm()


def classify_query(user_query: str) -> str:
    prompt = f"""
You are an intelligent AI router.

Classify the following user query into exactly ONE category:

1. NEWS -> for current events, politics, world affairs, latest updates, ongoing wars, recent incidents
2. SQL -> for business data questions like count, total sales, average, database records
3. PLOT -> for graphs, charts, trends, visualizations

Return ONLY one word:
NEWS
SQL
PLOT

User query: {user_query}
"""

    response = llm.invoke(prompt)
    route = response.content.strip().upper()

    # Safety fallback
    if route not in ["NEWS", "SQL", "PLOT"]:
        route = "SQL"

    return route


def route_query(user_query: str):
    route = classify_query(user_query)

    print(f"ROUTED TO -> {route}")

    if route == "NEWS":
        return news_tool(user_query)

    elif route == "PLOT":
        return plot_tool(user_query)

    else:
        return data_tool(user_query)