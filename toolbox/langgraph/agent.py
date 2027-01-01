"""LangChain: an agent that chooses between tools by itself and answers only from what they return.

Take it only when the way to the answer is not known before. Fixed steps are safer in graph.py or n8n.
Run it:  OPENAI_API_KEY must be set, then  python agent.py "When is the shop open on Sunday?"
Put it to use: into backend/, and "langchain" and "langchain-openai" with their versions into requirements.txt.
"""
import os
import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver

HOURS = {"saturday": "10:00 to 16:00", "sunday": "closed"}


@tool
def opening_hours(day: str) -> str:
    """The opening hours of one day of the week, in English."""
    return HOURS.get(day.strip().lower(), "No record found")


@tool
def add_up(numbers: list[float]) -> float:
    """The sum of numbers. Always use this, never calculate yourself."""
    return sum(numbers)


RULES = """Use at least one tool before you answer, and answer only from what the tools return.
A tool says "No record found"? Then say that you do not know it. Never guess.
Name the tool behind every fact in square brackets, for example [opening_hours]."""


def build():
    # GPT-6 Luna takes a temperature only when it does not think first. store: OpenAI must not keep the request
    model = ChatOpenAI(model=os.getenv("AI_MODEL", "gpt-6-luna"), reasoning_effort="none", temperature=0, store=False, timeout=50)
    return create_agent(model, [opening_hours, add_up], system_prompt=RULES, checkpointer=InMemorySaver())


def answer(agent, question, talk="talk-1"):
    """The same `talk` remembers what was said before. recursion_limit stops an agent that runs in circles."""
    result = agent.invoke({"messages": [("user", question)]}, {"configurable": {"thread_id": talk}, "recursion_limit": 12})
    used = [call["name"] for message in result["messages"] for call in getattr(message, "tool_calls", [])]
    return result["messages"][-1].text, used


if __name__ == "__main__":
    load_dotenv()  # the keys from .env
    text, used = answer(build(), sys.argv[1])
    print(text, "\nTools used:", used or "none. Do not trust this answer")
