import os
from typing import TypedDict

from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq
from tavily import TavilyClient

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
MODEL_NAME = "openai/gpt-oss-120b"
RESULT_PATH = os.path.join(os.path.dirname(__file__), "result.md")

if not GROQ_API_KEY:
    raise EnvironmentError("GROQ_API_KEY is missing in .env")
if not TAVILY_API_KEY:
    raise EnvironmentError("TAVILY_API_KEY is missing in .env")

llm = ChatGroq(
    model=MODEL_NAME,
    api_key=GROQ_API_KEY,
    temperature=0.3,
    max_tokens=700,
)
tavily_client = TavilyClient(api_key=TAVILY_API_KEY)


class State(TypedDict):
    user_input: str
    research_data: str
    skip_research: bool
    prompts: list[str]
    fb_script: str
    x_script: str
    yt_script: str
    medium_script: str
    final_output: str


def manager_route(state: State):
    """Decides whether to research the topic or skip to prompt generation."""
    prompt = f"""
    You are the Manager Agent. The user wants content about: "{state['user_input']}"

    Decide if you need to research the latest information from the web, or if you
    already know enough to proceed directly to prompt generation.

    Reply with exactly one word: "research" or "skip".
    """
    response = llm.invoke([{"role": "user", "content": prompt}])
    decision = response.content.strip().lower()
    return {"skip_research": decision == "skip"}


def research_agent(state: State):
    """Gathers latest web data about the topic using Tavily."""
    response = tavily_client.search(
        query=state["user_input"], max_results=5, search_depth="basic"
    )
    results = response.get("results", [])
    research_data = "\n".join(
        f"- {item.get('title', '')}: {item.get('content', '')[:500]} ({item.get('url', '')})"
        for item in results
    )
    return {"research_data": research_data}


def prompt_generator(state: State):
    """Creates 4 prompts for FB, X, YT, and Medium agents."""
    context = state.get("research_data", "")
    prompt = f"""
    You are the Prompt Generator Agent. The user topic is: "{state['user_input']}"

    Research data (if available):
    {context}

    Generate exactly 4 prompts, one for each platform: Facebook, X (Twitter), YouTube, Medium.
    Each prompt should be detailed and platform-specific. Return only the 4 prompts,
    each on a new line, numbered 1 to 4.
    """
    response = llm.invoke([{"role": "user", "content": prompt}])
    prompts = [line.strip() for line in response.content.strip().split("\n") if line.strip()]
    return {"prompts": prompts}


def fb_agent(state: State):
    """Generates a Facebook content script."""
    prompt = state["prompts"][0] if len(state["prompts"]) > 0 else state["user_input"]
    response = llm.invoke(
        [{"role": "user", "content": f"Write a concise Facebook content script (about 300 words) based on: {prompt}"}]
    )
    return {"fb_script": response.content}


def x_agent(state: State):
    """Generates an X (Twitter) content script."""
    prompt = state["prompts"][1] if len(state["prompts"]) > 1 else state["user_input"]
    response = llm.invoke(
        [{"role": "user", "content": f"Write a concise X (Twitter) content script (about 200 words) based on: {prompt}"}]
    )
    return {"x_script": response.content}


def yt_agent(state: State):
    """Generates a YouTube content script."""
    prompt = state["prompts"][2] if len(state["prompts"]) > 2 else state["user_input"]
    response = llm.invoke(
        [{"role": "user", "content": f"Write a concise YouTube video script (about 400 words) based on: {prompt}"}]
    )
    return {"yt_script": response.content}


def medium_agent(state: State):
    """Generates a Medium content script."""
    prompt = state["prompts"][3] if len(state["prompts"]) > 3 else state["user_input"]
    response = llm.invoke(
        [{"role": "user", "content": f"Write a concise Medium article (about 400 words) based on: {prompt}"}]
    )
    return {"medium_script": response.content}


def manager_final(state: State):
    """Writes the platform scripts to result.md without another oversized LLM call."""
    if not all([state.get("fb_script"), state.get("x_script"), state.get("yt_script"), state.get("medium_script")]):
        return {}
    if state.get("final_output"):
        return {}

    full_output = (
        f"# Content Package: {state['user_input']}\n\n"
        "## Facebook\n\n"
        f"{state['fb_script'].strip()}\n\n"
        "## X (Twitter)\n\n"
        f"{state['x_script'].strip()}\n\n"
        "## YouTube\n\n"
        f"{state['yt_script'].strip()}\n\n"
        "## Medium\n\n"
        f"{state['medium_script'].strip()}\n"
    )

    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        f.write(full_output)

    return {"final_output": full_output}


builder = StateGraph(State)

builder.add_node("manager_route", manager_route)
builder.add_node("research_agent", research_agent)
builder.add_node("prompt_generator", prompt_generator)
builder.add_node("fb_agent", fb_agent)
builder.add_node("x_agent", x_agent)
builder.add_node("yt_agent", yt_agent)
builder.add_node("medium_agent", medium_agent)
builder.add_node("manager_final", manager_final)

builder.add_edge(START, "manager_route")

builder.add_conditional_edges(
    "manager_route",
    lambda state: "skip" if state["skip_research"] else "research",
    {
        "skip": "prompt_generator",
        "research": "research_agent",
    },
)

builder.add_edge("research_agent", "prompt_generator")
builder.add_edge("prompt_generator", "fb_agent")
builder.add_edge("prompt_generator", "x_agent")
builder.add_edge("prompt_generator", "yt_agent")
builder.add_edge("prompt_generator", "medium_agent")
builder.add_edge("fb_agent", "manager_final")
builder.add_edge("x_agent", "manager_final")
builder.add_edge("yt_agent", "manager_final")
builder.add_edge("medium_agent", "manager_final")
builder.add_edge("manager_final", END)

graph = builder.compile()


def main():
    user_input = input("Enter a topic or idea for your content: ").strip()
    if not user_input:
        print("Please provide a topic.")
        return

    initial_state = {
        "user_input": user_input,
        "research_data": "",
        "skip_research": False,
        "prompts": [],
        "fb_script": "",
        "x_script": "",
        "yt_script": "",
        "medium_script": "",
        "final_output": "",
    }

    graph.invoke(initial_state)
    print(f"\nContent generation complete. Output written to {RESULT_PATH}")


if __name__ == "__main__":
    main()