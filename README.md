# Gemini AI Agent

An experimental Python assistant with a Gradio chat interface and tool-calling capabilities powered by Gemini and Smolagents.

## Features

- Gemini language-model integration through LiteLLM.
- Custom timezone lookup, optional web search, and image-link generation.
- Browser-based Gradio interface.

## Getting started

Install Python 3.10+ and the dependencies:

```bash
python -m pip install "smolagents[gradio,litellm,toolkit]" python-dotenv pytz pyyaml
```

Create a local `.env` file with a Gemini API key:

```dotenv
GEMINI_API_KEY=your_key_here
```

Keep this file private and do not commit it. Run `python ai.py`.

## Usage

Ask a question, request the time in a timezone, or try an image description. The external services require internet access and may change. The Gradio UI runs locally by default. Avoid sharing credentials or sensitive information in prompts.

## Project status

Learning prototype. Live inference and external services have not been verified. Do not treat generated answers as guaranteed correct.
