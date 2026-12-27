import datetime
import os
from pathlib import Path
import urllib.parse

import pytz
import yaml
from dotenv import load_dotenv
from smolagents import (
    DuckDuckGoSearchTool,
    GradioUI,
    LiteLLMModel,
    ToolCallingAgent,
    tool,
)

SCRIPT_DIR = Path(__file__).resolve().parent


@tool
def generate_image(prompt: str) -> str:
    """A tool that generates an image link based on a description.
    Args:
        prompt: A detailed description of the image to generate.
    """
    encoded_prompt = urllib.parse.quote(prompt, safe="")
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"
    return f"Here is the link to your generated image: {image_url}"


@tool
def get_current_time_in_timezone(timezone: str) -> str:
    """A tool that fetches the current local time in a specified timezone.
    Args:
        timezone: A string representing a valid timezone (e.g., 'America/New_York').
    """
    try:
        tz = pytz.timezone(timezone)
        local_time = datetime.datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")
        return f"The current local time in {timezone} is: {local_time}"
    except pytz.UnknownTimeZoneError:
        return f"Unknown timezone: {timezone}"


def main():
    # Load configuration from this project, regardless of the working directory.
    load_dotenv(dotenv_path=SCRIPT_DIR / ".env")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("GEMINI_API_KEY is missing. Set it in the project's .env file or environment.")

    # Never print the key or silently fall back to an unrelated model.
    model = LiteLLMModel(model_id="gemini/gemini-2.5-flash", api_key=api_key)

    agent_tools = [generate_image, get_current_time_in_timezone]
    try:
        agent_tools.insert(0, DuckDuckGoSearchTool())
    except Exception as exc:
        print(f"Warning: DuckDuckGoSearchTool unavailable: {exc}")

    agent = ToolCallingAgent(model=model, tools=agent_tools, max_steps=6, verbosity_level=1)

    # Apply an optional system prompt without replacing the other default templates.
    prompt_path = SCRIPT_DIR / "prompts.yaml"
    if prompt_path.exists():
        with prompt_path.open(encoding="utf-8") as stream:
            prompt_templates = yaml.safe_load(stream) or {}
        if isinstance(prompt_templates, dict):
            system_prompt = prompt_templates.get("system_prompt")
            if isinstance(system_prompt, str) and system_prompt:
                agent.prompt_templates["system_prompt"] = system_prompt

    # Keep the UI local by default.
    GradioUI(agent).launch(server_port=7860, share=False)


if __name__ == "__main__":
    main()
