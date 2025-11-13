# src/agent_core/agent.py

from langsmith import Client as LangSmithClient  # Replaces LangChainHub
from langchain.agents import create_agent       # Modern agent
from src.services.llm_service import get_llm
from src.agent_core.tools import ALL_TOOLS

# Initialize LangSmith client
client = LangSmithClient()

def create_agent_executor():
    """
    Returns a modern runnable agent (LangChain v1.x).
    """
    llm = get_llm()  # OllamaLLM instance

    # Pull prompt from LangSmith if needed (optional)
    # prompt_template = client.pull_prompt("hwchase17/react")

    # Create agent (modern v1.x API)
    agent = create_agent(
        model=llm,
        tools=ALL_TOOLS
    )

    return agent
