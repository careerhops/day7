import streamlit as st
from agent import route_query
import plotly.graph_objects as go

st.set_page_config(page_title="AI SQL Agent")

st.title("AI Multi Agent System")

query = st.text_input("Ask your query")

if st.button("Run"):
    result = route_query(query)

    if isinstance(result, go.Figure):
        st.plotly_chart(result)

    elif isinstance(result, dict):
        st.write(result)

    else:
        st.write(result)