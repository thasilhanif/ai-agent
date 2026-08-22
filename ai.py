import datetime
import pytz
import yaml
import os
import urllib.parse
from dotenv import load_dotenv

# Force python to look in the exact directory where main.py is located
script_dir = os.path.dirname(os.path.abspath(__file__))
dotenv_path = os.path.join(script_dir, ".env")
load_dotenv(dotenv_path=dotenv_path)

from smolagents import ToolCallingAgent, DuckDuckGoSearchTool, LiteLLMModel, GradioUI, tool

# 1. Load the hidden variables from your .env file
load_dotenv()

# 2. Retrieve the key securely from the environment
api_key = os.getenv("GEMINI_API_KEY")
print("Dotenv path:", dotenv_path)
print("API Key found:", api_key is not None)
print("API Key prefix:", api_key[:5] if api_key else "None")

if api_key:
    model = LiteLLMModel(
        model_id="gemini/gemini-2.5-flash", 
        api_key=api_key,
    )
else:
    print("Warning: GEMINI_API_KEY is missing. Falling back to default LiteLLMModel without a Gemini API key.")
    model = LiteLLMModel()

# 3. Define your custom tools
@tool
def generate_image(prompt: str) -> str:
    """A tool that generates an image based on a description and returns the URL.
    Args:
        prompt: A detailed description of the image to generate.
    """
    # Using a free, keyless service that returns a generated image as a URL
    encoded_prompt = urllib.parse.quote(prompt)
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
    except Exception as e:
        return f"Error fetching time for timezone '{timezone}': {str(e)}"

# 4. Initialize the tool list
agent_tools = [generate_image, get_current_time_in_timezone]

try:
    # DuckDuckGoSearchTool enables the agent to answer general questions
    agent_tools.insert(0, DuckDuckGoSearchTool())
except Exception as e:
    print(f"Warning: DuckDuckGoSearchTool unavailable: {e}")

# 5. Load system prompt from prompts.yaml file if it exists
prompt_templates = {}
if os.path.exists("prompts.yaml"):
    with open("prompts.yaml", 'r', encoding='utf-8') as stream:
        prompt_templates = yaml.safe_load(stream) or {}

# 6. Initialize the Agent
agent = ToolCallingAgent(
    model=model,
    tools=agent_tools,
    max_steps=6,
    verbosity_level=1,
)

# Apply custom system prompt if found
if isinstance(prompt_templates, dict) and prompt_templates.get("system_prompt"):
    agent.prompt_templates["system_prompt"] = prompt_templates["system_prompt"]

# 7. Launch the UI
GradioUI(agent).launch(
    server_port=7860,
    share=True
)