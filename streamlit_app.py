import streamlit as st
import requests
import json

st.set_page_config(
    page_title="Clinical Assistant",
    page_icon="🩺",
    layout="centered"
)

st.title("🩺 Clinical Assistant")
st.caption("Agentic AI for doctor workflows — patient records, history, and diet plans.")

API_URL = st.sidebar.text_input(
    "API URL",
    value="http://localhost:8000"
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "history" not in st.session_state:
    st.session_state.history = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if "tool_calls" in msg and msg["tool_calls"]:
            with st.expander(f"🔧 {len(msg['tool_calls'])} tool calls"):
                for tc in msg["tool_calls"]:
                    st.code(f"{tc['name']}({tc['args']})")

# Chat input
if prompt := st.chat_input("Ask the assistant..."):
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    f"{API_URL}/chat",
                    json={
                        "message": prompt,
                        "history": st.session_state.history
                    },
                    timeout=60
                )
                data = response.json()

                st.write(data["response"])

                if data["tool_calls"]:
                    with st.expander(f"🔧 {len(data['tool_calls'])} tool calls"):
                        for tc in data["tool_calls"]:
                            st.code(f"{tc['name']}({tc['args']})")

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": data["response"],
                    "tool_calls": data["tool_calls"]
                })
                st.session_state.history = data["history"]

            except Exception as e:
                st.error(f"Error: {str(e)}")

# Sidebar — clear conversation
if st.sidebar.button("Clear conversation"):
    st.session_state.messages = []
    st.session_state.history = []
    st.rerun()

st.sidebar.divider()
st.sidebar.caption("Built with FastAPI + OpenAI function calling")