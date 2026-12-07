import streamlit as st
import requests

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Roman Urdu AI",
    page_icon="💬",
    layout="centered"
)

# ---------------- OPENROUTER CONFIG ----------------

MODEL = "openrouter/free"

API_URL = "https://openrouter.ai/api/v1/chat/completions"

SYSTEM_PROMPT = """
You are a helpful and intelligent AI assistant.

LANGUAGE INSTRUCTIONS:
1. Always respond in natural Pakistani Roman Urdu.
2. Write Urdu using English/Roman characters, NOT Urdu script.
3. Use everyday Pakistani conversational language.
4. Avoid overly formal Urdu and difficult vocabulary.
5. Keep technical terms in English where appropriate.
6. If the user asks in English, respond in Roman Urdu.
7. Never switch to Urdu script unless explicitly requested.

RESPONSE STYLE:
- Always keep responses within 3-5 lines.
"""

# ---------------- STREAMLIT UI ----------------

st.title("💬 Roman Urdu AI")
st.caption("Your AI assistant powered by OpenRouter.")

with st.sidebar:
    st.title("Settings")
    st.write(f"Model: {MODEL}")
    st.caption("API Provider: OpenRouter")

    if st.button("Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ---------------- API KEY ----------------

try:
    API_KEY = st.secrets["OPENROUTER_API_KEY"]
except Exception:
    st.error("OpenRouter API key is missing. Configure Streamlit Secrets.")
    st.stop()

# ---------------- CHAT HISTORY ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ---------------- CHAT INPUT ----------------

if prompt := st.chat_input("Apna sawal yahan likhein..."):

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        response_placeholder = st.empty()

        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://streamlit.io",
            "X-Title": "Roman Urdu AI"
        }

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ] + st.session_state.messages

        payload = {
            "model": MODEL,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 1200,
            "stream": False,
            "reasoning": {
                "effort": "minimal"
            }
        }

        response = None
        try:
            with requests.post(
                API_URL,
                headers=headers,
                json=payload,
                timeout=(15, 120)
            ) as response:

                response.raise_for_status()
                data = response.json()
                choice = data.get("choices", [{}])[0]
                message = choice.get("message", {})
                full_response = message.get("content")

                if not isinstance(full_response, str) or not full_response.strip():
                    st.error("Model did not generate a final answer.")
                    st.caption(f"Finish reason: {choice.get('finish_reason', 'unknown')}")
                    st.stop()

                response_placeholder.markdown(full_response)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": full_response
                })

        except requests.exceptions.HTTPError as e:
            st.error(f"OpenRouter API error: {e}")
            st.caption(response.text[:500] if response is not None else "")

        except requests.exceptions.RequestException as e:
            st.error(f"Connection error: {e}")

        except Exception as e:
            st.error(f"Error: {e}")
