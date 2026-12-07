"""
AI Chat With Your Data (Gemini version, free tier)
--------------------------------------------------
Setup:
    pip install streamlit pandas google-genai
    $env:GEMINI_API_KEY="your-key"           # PowerShell
Run:
    streamlit run chat_with_data_gemini.py
"""

import io
import contextlib

import pandas as pd
import streamlit as st
from google import genai
from google.genai import types

MODEL = "gemini-3.5-flash"  # if you get a "model not found" error, try "gemini-2.5-flash"
client = genai.Client()  # reads GEMINI_API_KEY from the environment


def describe_df(df: pd.DataFrame) -> str:
    buf = io.StringIO()
    df.info(buf=buf)
    return f"{buf.getvalue()}\n\nFirst 5 rows:\n{df.head().to_string()}"


def ask_llm(system: str, user: str) -> str:
    resp = client.models.generate_content(
        model=MODEL,
        contents=user,
        config=types.GenerateContentConfig(system_instruction=system),
    )
    return resp.text


def generate_code(df: pd.DataFrame, question: str) -> str:
    system = (
        "You are a data analyst. You are given a pandas DataFrame named `df`. "
        "Write Python code that answers the user's question and stores the final "
        "answer in a variable called `result`. Use only pandas (as `pd`). "
        "Return ONLY code, no explanations, no markdown fences."
    )
    user = f"DataFrame info:\n{describe_df(df)}\n\nQuestion: {question}"
    code = ask_llm(system, user)
    return code.replace("```python", "").replace("```", "").strip()


def run_code(df: pd.DataFrame, code: str):
    """Runs generated code. Fine for a local demo; sandbox it before deploying publicly."""
    scope = {"df": df.copy(), "pd": pd}
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            exec(code, {"__builtins__": __builtins__}, scope)
        return scope.get("result", out.getvalue() or "No result produced."), None
    except Exception as e:
        return None, str(e)


def answer_question(df: pd.DataFrame, question: str):
    code = generate_code(df, question)
    result, error = run_code(df, code)

    if error:  # one automatic retry, feeding the error back
        code = generate_code(
            df, f"{question}\n\nYour previous code failed with: {error}\nPrevious code:\n{code}"
        )
        result, error = run_code(df, code)
        if error:
            return f"Sorry, I couldn't answer that. Error: {error}", code, None

    explanation = ask_llm(
        "Explain the result to a non-technical person in 1-3 sentences. Be accurate; don't invent numbers.",
        f"Question: {question}\n\nResult:\n{result}",
    )
    return explanation, code, result


# ---------------- UI ----------------
st.set_page_config(page_title="Chat With Your Data", page_icon="📊")
st.title("📊 Chat With Your Data")

uploaded = st.file_uploader("Upload a CSV", type="csv")

if uploaded:
    df = pd.read_csv(uploaded)
    st.dataframe(df.head())

    if "history" not in st.session_state:
        st.session_state.history = []

    for msg in st.session_state.history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    if question := st.chat_input("Ask something about your data..."):
        st.session_state.history.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                answer, code, result = answer_question(df, question)
            st.write(answer)
            if isinstance(result, (pd.DataFrame, pd.Series)):
                st.dataframe(result)
            with st.expander("Show generated code"):
                st.code(code, language="python")

        st.session_state.history.append({"role": "assistant", "content": answer})
else:
    st.info("Upload a CSV to get started.")
