import streamlit as st

from agents.rag_agent import run

st.title("🏦 Banking Chatbot")

query = st.text_input(
   "Ask question"
)

if st.button("Send"):

    if query:

        answer = run(query)

        st.write(
           "Bot:",
           answer
        )