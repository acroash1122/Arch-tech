import streamlit as st
import requests
import json

st.set_page_config(page_title="Chat with Phi-3 Mini", page_icon="🤖")

st.title("💬 Chat with Phi-3 Mini (Ollama)")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Reset chat
if st.sidebar.button("Reset Chat"):
    st.session_state.messages = []
    st.rerun()

# Show previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# User input
if prompt := st.chat_input("Type your message..."):
    # Add user msg
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Ollama API call
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": "phi3:mini",   # ✅ Correct model name
        "prompt": prompt,
        "stream": True
    }

    response_text = ""

    with st.chat_message("assistant"):
        placeholder = st.empty()
        try:
            with requests.post(url, json=payload, stream=True) as r:
                for line in r.iter_lines():
                    if line:
                        try:
                            data = json.loads(line.decode("utf-8"))
                            token = data.get("response", "")
                            response_text += token
                            placeholder.markdown(response_text)

                            # Debug print in terminal
                            print("TOKEN:", token)

                            if data.get("done", False):
                                break
                        except json.JSONDecodeError as e:
                            print("JSON ERROR:", e, "LINE:", line)
        except requests.exceptions.RequestException as e:
            st.error(f"⚠️ Request failed: {e}")

    # Save assistant msg
    if response_text.strip():
        st.session_state.messages.append(
            {"role": "assistant", "content": response_text}
        )
