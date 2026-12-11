# Multi-Agent AI Content Generation System

An AI-powered content generation system built with **Python, LangGraph, and Groq**.

Instead of asking one AI agent to handle everything, this project uses multiple specialized agents. Each agent has a specific responsibility, from researching a topic to generating content for different platforms.

The system can generate content for:

- Facebook
- X (Twitter)
- YouTube
- Medium

## Overview

Imagine running a small content agency.

You have:
- A manager who decides what needs to be done.
- A researcher who gathers relevant information.
- A prompt generator who prepares instructions for each platform.
- Specialized writers who create content for their respective platforms.
- A final manager who collects all the generated content.

This project follows a similar approach using AI agents.

Each agent has a focused responsibility, and LangGraph manages how information moves between them.

## Architecture

The workflow follows this structure:

```mermaid
flowchart TD
    A([START]) --> B[Manager / Route Decision]
    B -->|Research Required| C[Research Agent]
    B -->|Skip Research| D[Prompt Generator]
    C --> D

    D --> E[Facebook Agent]
    D --> F[X Agent]
    D --> G[YouTube Agent]
    D --> H[Medium Agent]

    E --> I[Final Manager]
    F --> I
    G --> I
    H --> I

    I --> J[Save result.md]
    J --> K([END])
```

### How It Works

**1. Manager / Route Decision**

The workflow starts with the manager agent.

It analyzes the user's topic and decides whether additional research is required.

- If research is needed, the workflow moves to the Research Agent.
- Otherwise, it skips research and moves directly to the Prompt Generator.

**2. Research Agent**

The research agent uses the Tavily Search API to collect relevant information about the given topic.

It retrieves up to five search results and provides the gathered information to the next stage.

**3. Prompt Generator**

After research, the prompt generator prepares separate instructions for each platform.

It creates four platform-specific prompts:

- Facebook content prompt
- X content prompt
- YouTube script prompt
- Medium article prompt

This helps each agent understand the content format and requirements of its platform.

**4. Specialized Content Agents**

The system has four specialized agents.

| Agent | Responsibility |
|---|---|
| Facebook Agent | Generates Facebook content |
| X Agent | Creates short-form content for X |
| YouTube Agent | Generates YouTube scripts |
| Medium Agent | Writes Medium articles |

All four agents use the same Groq LLM configuration but have different instructions and responsibilities.

LangGraph allows these branches to execute in parallel after the Prompt Generator, rather than requiring each content agent to wait for the previous one.

**5. Final Manager**

Once the content agents finish their work, the final manager collects their outputs.

It combines the generated content and saves everything into:

```text
result.md
```

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| LangGraph | Manages the agent workflow |
| Groq | Provides LLM inference |
| GPT-OSS-120B | Language model used by the agents |
| Tavily | Web search and research |
| python-dotenv | Loads environment variables |

## Key LangGraph Concepts Used

This project demonstrates three important LangGraph concepts.

### 1. State

State is the shared data structure that carries information between nodes.

This project uses Python's `TypedDict` to define its state.

```python
class State(TypedDict):
    user_input: str
    research_data: str
    skip_research: bool
    prompts: dict
    fb_script: str
    x_script: str
    yt_script: str
    medium_script: str
    final_output: str
```

Each agent reads the information it needs and contributes its output to the shared workflow state.

### 2. Nodes

Nodes represent individual steps or functions in the workflow.

For example:

```python
def research_agent(state: State):
    # Research the given topic
    # Return the collected research
    pass
```

Other nodes handle routing, prompt generation, content creation, and final output collection.

### 3. Edges

Edges define how the workflow moves from one node to another.

This project uses:

- Normal edges to connect sequential steps.
- Conditional edges to decide whether research should be performed.
- Parallel branches to run the four content generation agents.

## Project Structure

```text
multi-agent-content-generator/
│
├── main.py
├── .env
├── .gitignore
├── requirements.txt
└── result.md
```

> Adjust the filenames above if your actual project uses a different structure.

## Getting Started

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/multi-agent-content-generator.git

cd multi-agent-content-generator
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

If you don't have a `requirements.txt` file yet, install the required packages:

```bash
pip install langgraph langchain-groq tavily-python python-dotenv
```

### 4. Configure Environment Variables

Create a `.env` file in the project's root directory.

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

You can obtain your API keys from:

- [Groq Console](https://console.groq.com/)
- [Tavily](https://tavily.com/)

Never commit your API keys to GitHub.

### 5. Run the Project

If your main Python file is named `main.py`:

```bash
python main.py
```

Enter a topic when prompted and let the workflow generate content for the supported platforms.

## Example Output

For example, you can provide:

```text
Topic: Why developers should learn AI engineering
```

The system generates four different content formats:

```text
result.md
│
├── Facebook Content
│
├── X (Twitter) Content
│
├── YouTube Script
│
└── Medium Article
```

Each output is generated by its respective specialized agent.

## Why Multi-Agent Architecture?

A single AI agent can generate content for multiple platforms. So why use multiple agents?

The main advantage is **separation of responsibilities**.

Each agent focuses on a specific output format instead of handling multiple different tasks through one large instruction.

This architecture can make workflows easier to organize, extend, and maintain.

However, multi-agent systems also introduce trade-offs.

### Advantages

- **Specialization:** Each agent has a focused responsibility.
- **Modularity:** Individual agents can be updated independently.
- **Parallel execution:** Independent content generation tasks can run concurrently.
- **Extensibility:** New agents can be added for additional platforms.
- **Workflow control:** LangGraph provides structured control over agent execution.

### Disadvantages

- **Higher token usage:** Multiple agents can require more LLM calls.
- **Increased cost:** More calls can mean higher API expenses.
- **Latency:** Research and coordination can add execution time.
- **Complexity:** Managing shared state and agent communication requires additional effort.
- **Debugging:** Problems across multiple nodes can be harder to trace.

**Important:** Multi-agent architecture is not automatically better than a single-agent approach. For simple tasks, one well-designed agent may be cheaper and easier to maintain.

## Future Improvements

Some improvements that could make this project more production-ready:

- Add structured output validation using Pydantic.
- Add retry mechanisms for failed agent executions.
- Introduce human approval before publishing content.
- Add persistent state and conversation memory.
- Support additional platforms such as LinkedIn and Instagram.
- Compare single-agent and multi-agent performance.
- Add logging and token usage tracking.

## What I Learned

Building this project helped me understand how multiple AI agents can collaborate through a structured workflow.

More importantly, I learned that creating multiple agents is not just about giving different names to LLM calls. The real challenge is designing responsibilities, managing shared state, controlling execution flow, and deciding when a multi-agent architecture is actually necessary.

## Author

**Jawad Sher**

- GitHub: [@JawadSher](https://github.com/JawadSher)
- Portfolio: [jawadsher.github.io](https://jawadsher.github.io)
- Medium: [@jawadsher](https://medium.com/@jawadsher)

---

If you find this project useful, consider giving the repository a ⭐.
