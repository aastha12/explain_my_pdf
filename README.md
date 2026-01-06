# Explain My PDF:

- Provides AI-generated summaries of PDFs in different tones (TL;DR, Brain Rot, ELI5)
- Upload PDF and parse it using `LlamaPDFParser`
- Runs an **agent pipeline** using **Google ADK**:
  1. **Document Analyzer Agent**: Extracts key information from the PDF
  2. **Tone Generator Agent**: Generates summary in the selected tone
  3. **Orchestrator Agent**: Coordinates the flow PDF → Analyzer → Tone Generator → Output
- Evaluates summaries with metrics like compression ratio, word count, tone adherence (LLM-based), and factual consistency (LLM-based) using **Langfuse**
- Built with **Python 3.12**, **Streamlit** for the UI, **asyncio** for async processing, **langfuse** for tracing & evaluation, **Google ADK** for for agents and **LlamaPDFParser** for PDF parsing.

# UI:
![image_info](/images/pdf_output_1.png)

![image_info](/images/pdf_output_2.png)

![image_info](/images/pdf_output_3.png)

# Langfuse:

![image_info](/images/langfuse_output.png)

# How to Run Locally:

1. Clone the repo
2. Create and activate a Python virtual environment:
```
python3 -m venv .venv
source .venv/bin/activate   # macOS/Linux
.venv\Scripts\activate      # Windows
```

3. Sync your dependencies with uv using `uv sync`
4. Copy & rename the `.env.copy` to `.env` and enter your actual API key values in it.
5. Run the app using `streamlit run main.py`
6. Open the Streamlit UI in your browser to upload PDFs, generate summaries, and see results. You can also view evaluation traces and scores in the Langfuse UI using your credentials.
