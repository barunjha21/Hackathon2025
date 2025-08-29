from app.src.utils.query_validator import is_safe_sql
from app.src.agents.sql_agent import NL2SQLAgent
from app.src.utils.db import get_db, run_sql
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
import sys
import os
import speech_recognition as sr


def speech_to_text():
    # Initialize recognizer
    recognizer = sr.Recognizer()

    # Capture audio from microphone
    with sr.Microphone() as source:
        print("Please speak something...")
        # optional: reduce background noise
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)

    try:
        # Recognize speech using Google Web Speech API
        text = recognizer.recognize_google(audio)
        return text
    except sr.UnknownValueError:
        return "Sorry, could not understand the audio"
    except sr.RequestError:
        return "Could not request results; check your internet connection"


# Add the project root (hackathon1-swiftstack) to Python path
sys.path.append(os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../..")))


# Now imports will work

# Load environment variables
load_dotenv()
# Streamlit page setup
st.set_page_config(page_title="Your wish to my command", layout="wide")
st.title("🏦 MyQuery Genie")

# Initialize session state variables
if "captured_speech" not in st.session_state:
    st.session_state.captured_speech = ""
if "approved_query" not in st.session_state:
    st.session_state.approved_query = ""

# Voice input button
if st.button("_Voice Input_"):
    st.session_state.captured_speech = speech_to_text()

# Show captured speech and approve button
if st.session_state.captured_speech:
    st.write("You said:", st.session_state.captured_speech)
    choice = st.radio("_Use the text ?_", ("Yes", "Try again"))
    if choice == "Yes":
        st.session_state.approved_query = st.session_state.captured_speech
    else:
        st.session_state.approved_query = " "
st.write(" OR ")
# Text input, prefilling with approved query if available
user_q = st.text_input(
    "Please Type, what would you wish me to query:",
    value=st.session_state.approved_query
)


# Initialize DB (created by src/data/setup_db.py)
db_path = os.environ.get("SQLITE_PATH", "src/data/banking.db")
engine = get_db(db_path)

# Initialize Agent
agent = NL2SQLAgent(model_name=os.environ.get("MODEL_NAME", "gpt-4o-mini"))

# Sidebar options

with st.sidebar:
    st.header("Options")
    temperature = st.slider("Creativity (temperature)", 0.0, 1.0, 0.0, 0.1)
    agent.temperature = temperature
    st.caption(f"DB: `{db_path}`")


# Session state for history
if "history" not in st.session_state:
    st.session_state.history = []

# Run button
if st.button("Run", type="primary") and user_q:
    with st.spinner("Translating NL → SQL and executing..."):
        sql_text, reasoning = agent.nl_to_sql(user_q)

        st.subheader("Generated SQL")
        st.code(sql_text, language="sql")

        if not is_safe_sql(sql_text):
            st.error(
                "❌ SQL blocked by safety validator (potentially destructive or unsafe).")
        else:
            try:
                df = run_sql(engine, sql_text)
                st.subheader("Results")
                if df.empty:
                    st.info("No rows returned.")
                else:
                    st.dataframe(df, use_container_width=True)

                st.subheader("Agent Reasoning (concise)")
                st.write(reasoning)

                st.session_state.history.append(
                    {"q": user_q, "sql": sql_text, "rows": len(df)}
                )
            except Exception as e:
                st.error(f"Execution error: {e}")

# Show history
if st.session_state.history:
    st.subheader("History")
    st.table(pd.DataFrame(st.session_state.history))
