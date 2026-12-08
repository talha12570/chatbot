
import streamlit as st
import requests

# ---------------- CONFIGURATION ----------------

MODEL = "meta-llama/llama-3.1-8b-instruct"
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

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Roman Urdu AI Chatbot",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 Roman Urdu AI Chatbot")
st.caption("Powered by Llama 3.1 8B Instruct")

# ---------------- SESSION STATE ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.header("Settings")

    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.caption("Model: Llama 3.1 8B Instruct")

# ---------------- DISPLAY CHAT HISTORY ----------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ---------------- CHAT INPUT ----------------

user_input = st.chat_input("Apna message likhein...")

if user_input:

    # Save and display user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate assistant response
    with st.chat_message("assistant"):

        try:
            api_key = st.secrets["OPENROUTER_API_KEY"]

            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://streamlit.io",
                "X-Title": "Roman Urdu Chatbot"
            }

            payload = {
                "model": MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT
                    },
                    *st.session_state.messages
                ],
                "temperature": 0.7,
                "max_tokens": 500,
                "stream": False
            }

            with st.spinner("Soch raha hoon..."):

                response = requests.post(
                    API_URL,
                    headers=headers,
                    json=payload,
                    timeout=60
                )

                response.raise_for_status()

                result = response.json()
                reply = result["choices"][0]["message"]["content"]

                if not reply or not reply.strip():
                    st.error("Model ne empty response return kiya.")
                    st.stop()

            st.markdown(reply)

            # Save assistant response
            st.session_state.messages.append({
                "role": "assistant",
                "content": reply
            })

        except requests.exceptions.HTTPError:
            st.error(f"API Error: {response.status_code}")
            st.code(response.text)

        except requests.exceptions.Timeout:
            st.error("Request timeout. Dobara try karein.")

        except requests.exceptions.RequestException as e:
            st.error(f"Connection error: {e}")

        except KeyError:
            st.error("API key ya response field missing hai.")

        except Exception as e:
            st.error(f"Unexpected error: {e}")
