import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000/chat"

st.set_page_config(page_title="Bhagavad Gita AI Companion")
st.title("Bhagavad Gita AI Companion")

if "session_id" not in st.session_state:
    st.session_state.session_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("Ask a question about the Bhagavad Gita")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    payload = {"question": question, "session_id": st.session_state.session_id}
    response = requests.post(API_URL, json=payload)
    response.raise_for_status()
    data = response.json()

    st.session_state.session_id = data["session_id"]
    answer = data["answer"]

    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.write(answer)
