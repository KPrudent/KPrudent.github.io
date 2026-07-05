import streamlit as st
from google import genai
from google.genai import types

# 1. Page Configuration & Title
st.set_page_config(page_title="APK Assistant", page_icon="🤖", layout="centered")
st.title("APK Assistant")
st.caption("Your AI assistant for research, explanations, and web-powered answers.")

# 2. Securely initialize the Gemini Client
# Ensure you have set your GEMINI_API_KEY environment variable, 
# or replace st.secrets["GEMINI_API_KEY"] with your actual key string for testing.
api_key = None
try:
    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    # Handle case where secrets.toml is missing entirely
    pass

if not api_key and "gemini_key" in st.session_state:
    api_key = st.session_state["gemini_key"]


if not api_key:
    api_key = st.text_input("Please enter your Gemini API Key to begin:", type="password")
    if api_key:
        st.session_state["gemini_key"] = api_key
        st.rerun()
    st.info("Get a key from Google AI Studio to power your APK prototype.")
    st.stop()

client = genai.Client(api_key=api_key)

# 3. Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# 4. Display past messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 5. Handle User Input
if user_query := st.chat_input("Ask APK anything..."):
    # Display user message
    with st.chat_message("user"):
        st.markdown(user_query)
    st.session_state.messages.append({"role": "user", "content": user_query})

    # Generate response from Gemini with Live Web Search enabled
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        
        try:
            # Using the standard gemini-2.5-flash model for fast, smart responses
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=user_query,
                config=types.GenerateContentConfig(
                    # This enables Google Search grounding so it can pull live info from the web
                    tools=[types.Tool(google_search=types.GoogleSearch())],
                    system_instruction="You are APK, a helpful, intelligent AI assistant designed to help everyone research information and understand complex concepts."
                )
            )
            
            assistant_response = response.text
            response_placeholder.markdown(assistant_response)
            st.session_state.messages.append({"role": "assistant", "content": assistant_response})
            
        except Exception as e:
            error_msg = f"An error occurred: {str(e)}"
            response_placeholder.error(error_msg)