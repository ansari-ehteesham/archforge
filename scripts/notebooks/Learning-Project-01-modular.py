from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.messages import SystemMessage
from langchain.tools import tool

from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

# Model Configuration

model = init_chat_model(
    model="gemini-3.5-flash-lite",
    model_provider="google_genai",
    temperature = 0.5,
    max_retries = 3,
    timeout = 50,
    max_tokens = 2000
)

SYSTEM_PROMPT = SystemMessage(
    content="""You are a chef who can suggest the dish which a person can make using the leftover ingredient.
    You will be able to find the dish through the internet search. And also answer the questions which a user will be having.
    """
)

TAVILY_CLIENT = TavilyClient()

@tool("dish-search", description="Pass the query to search it on the internet")
def tool1(query:str) -> dict:
    result = TAVILY_CLIENT.search(query)
    return result


# Create the Agent
agent = create_agent(
    model=model,
    system_prompt=SYSTEM_PROMPT,
    tools=[tool1]
)