# Vital-Image-Analysis-Medical-AI-Assistant-

A simple Streamlit + Google Gemini demo app that analyzes uploaded medical images and generates non-diagnostic observations.

✨ Features

Upload medical images (.png, .jpg, .jpeg)

AI-powered observation-only analysis (Gemini multimodal model)

Structured output:

Image Quality

Visible Observations (Non-diagnostic)

Context & Next Steps (Generic)

Built-in safety guardrails:

Strong system prompt

Sanitization of diagnostic terms

Clear disclaimers

## Getting started

1. Clone the repo.
2. Install necessary libraries ( pip install streamlit google-generativeai)
3. In the file api_key.py, update your api key
4. To run : streamlit run app.py

⚠️ Disclaimer

This project is for educational and demonstration purposes only.
It is not intended for medical diagnosis, treatment, or professional use.
Always consult a licensed medical professional for health-related concerns.
