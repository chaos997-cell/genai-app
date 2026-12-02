import os

import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="My GenAI App", page_icon="🤖")
st.title("🤖 My GenAI App")
st.caption("Ask anything and get an answer from Google Gemini (free tier).")


def get_api_key():
    """Read the key from Streamlit secrets (Streamlit Cloud) or env vars (Hugging Face)."""
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    return os.environ.get("GEMINI_API_KEY")


api_key = get_api_key()

if not api_key:
    st.error("GEMINI_API_KEY is not set. Add it in the platform's Secrets settings.")
    st.stop()

client = genai.Client(api_key=api_key)

if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.header("Settings")
    model = st.selectbox("Model", ["gemini-2.5-flash", "gemini-2.5-flash-lite"])
    temperature = st.slider("Creativity", 0.0, 1.5, 0.7, 0.1)
    if st.button("Clear chat"):
        st.session_state.history = []
        st.rerun()

for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

prompt = st.chat_input("Type your question...")

if prompt:
    st.session_state.history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    contents = [
        {
            "role": "user" if m["role"] == "user" else "model",
            "parts": [{"text": m["content"]}],
        }
        for m in st.session_state.history
    ]

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                resp = client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        temperature=temperature,
                        system_instruction="You are a helpful assistant.",
                    ),
                )
                answer = resp.text
            except Exception as e:
                answer = f"Sorry, something went wrong: {e}"
        st.write(answer)

    st.session_state.history.append({"role": "assistant", "content": answer})
