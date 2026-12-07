# 📊 AI Chat With Your Data

Ask questions about any CSV file in plain English. No SQL needed.

The app uses an LLM (Google Gemini) to turn your question into pandas code, runs that code on your data, and explains the result in simple language.

![App screenshot](screenshot.png)

## How it works

1. Upload a CSV file.
2. The app sends the LLM only the column names, data types and a few sample rows, never the full dataset.
3. The LLM writes pandas code that answers your question.
4. The code runs locally, and if it fails, the error is sent back for one automatic retry.
5. The LLM explains the result in 1-3 plain-English sentences.

You can expand **Show generated code** under every answer to see exactly what was run.

## Tech stack

- Python
- Pandas
- Streamlit
- Google Gemini API (`google-genai`)

## Setup

1. Clone the repo:
   ```
   git clone https://github.com/vivekgaykar18/ai-chat-with-your-data.git
   cd ai-chat-with-your-data
   ```
2. Install the dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey) and set it:

   Windows (PowerShell):
   ```
   $env:GEMINI_API_KEY="your-key-here"
   ```
   Mac/Linux:
   ```
   export GEMINI_API_KEY="your-key-here"
   ```
4. Run the app:
   ```
   streamlit run chat_with_data_gemini.py
   ```
   It opens at http://localhost:8501.

## Example questions

- Which product had the highest total sales?
- What is the average value of each category?
- Show the top 5 rows by revenue.
- How many missing values are in each column?

## Limitations

- The generated code is run with `exec`, which is fine for local use but should be sandboxed before any public deployment.
- Works with one CSV at a time.
- LLM answers can be wrong, so check the generated code when accuracy matters.

## Ideas for improvement

- Chart generation (matplotlib or Plotly)
- Support for multiple tables or a SQL database
- An evaluation set of test questions to measure accuracy
- Sandboxed code execution

## Author

Vivek Gaykar
