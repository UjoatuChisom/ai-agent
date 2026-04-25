from langgraph.graph import StateGraph
from typing import TypedDict, List
from datetime import datetime
import requests
import sqlite3
import logging
from openai import OpenAI
import os
from dotenv import load_dotenv

from app.memory import save_memory, search_memory

# =========================
# ⚙️ SETUP
# =========================
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

logging.basicConfig(level=logging.INFO)

VECTOR_TIMEOUT = 5


# =========================
# 🧠 STATE
# =========================
class State(TypedDict):
    input: str
    memory: List[str]
    output: str
    user_id: str
    next: str
    tool: str


# =========================
# 🔁 RETRY HELPER (NEW)
# =========================
def safe_call(fn, *args, retries=2):
    for _ in range(retries):
        try:
            return fn(*args)
        except Exception:
            continue
    return "Failed after retries"


# =========================
# 🌐 WEB SEARCH TOOL
# =========================
def web_search(query: str):
    try:
        url = f"https://api.duckduckgo.com/?q={query}&format=json"
        res = requests.get(url, timeout=VECTOR_TIMEOUT).json()

        return res.get("AbstractText", "No results found")

    except Exception as e:
        return f"Web search error: {str(e)}"


# =========================
# 🌦️ WEATHER TOOL (NEW)
# =========================
def get_weather(city: str):
    try:
        url = f"https://wttr.in/{city}?format=3"
        res = requests.get(url, timeout=VECTOR_TIMEOUT)

        return res.text

    except Exception as e:
        return f"Weather error: {str(e)}"


# =========================
# 🗄️ DATABASE TOOL (NEW)
# =========================
def query_database(_: str):
    try:
        conn = sqlite3.connect("data.db")
        cursor = conn.cursor()

        cursor.execute("SELECT name, age FROM users LIMIT 5")
        rows = cursor.fetchall()

        conn.close()

        return str(rows)

    except Exception as e:
        return f"DB error: {str(e)}"


# =========================
# 🔧 TOOL NODE
# =========================
def run_tool(state: State):
    tool = state.get("tool")
    user_input = state["input"]

    logging.info(f"🔧 Running tool: {tool}")

    if tool == "time":
        return {
            **state,
            "output": f"Current time is {datetime.now().strftime('%H:%M:%S')}"
        }

    elif tool == "search":
        result = safe_call(web_search, user_input)
        return {**state, "output": result}

    elif tool == "weather":
        result = safe_call(get_weather, user_input)
        return {**state, "output": result}

    elif tool == "database":
        result = safe_call(query_database, user_input)
        return {**state, "output": result}

    return state


# =========================
# 🧠 PLANNER NODE
# =========================
def plan(state: State):
    user_input = state["input"].lower()

    if "time" in user_input:
        return {**state, "next": "tool", "tool": "time"}

    elif "weather" in user_input:
        return {**state, "next": "tool", "tool": "weather"}

    elif "search" in user_input or "who is" in user_input or "what is" in user_input:
        return {**state, "next": "tool", "tool": "search"}

    elif "database" in user_input or "users" in user_input:
        return {**state, "next": "tool", "tool": "database"}

    return {**state, "next": "llm"}


# =========================
# 🤖 LLM NODE
# =========================
def call_model(state: State):
    user_input = state["input"]
    user_id = state["user_id"]

    logging.info("🤖 Calling LLM...")

    memories = search_memory(user_input, user_id)
    context = "\n".join(memories)

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful AI assistant with memory of past conversations."
                },
                {
                    "role": "user",
                    "content": f"""
Context from memory:
{context}

User question:
{user_input}
"""
                }
            ]
        )

        answer = response.choices[0].message.content

    except Exception as e:
        answer = f"Error: {str(e)}"

    return {**state, "output": answer}


# =========================
# 💾 MEMORY NODE
# =========================
def save_memory_node(state: State):
    user_input = state["input"]
    user_id = state["user_id"]
    output = state["output"]

    save_memory(f"User: {user_input}", user_id)
    save_memory(f"AI: {output}", user_id)

    return state


# =========================
# 🏗️ BUILD GRAPH
# =========================
builder = StateGraph(State)

builder.add_node("planner", plan)
builder.add_node("tool", run_tool)
builder.add_node("llm", call_model)
builder.add_node("memory", save_memory_node)

builder.set_entry_point("planner")

builder.add_conditional_edges(
    "planner",
    lambda state: state["next"],
    {
        "tool": "tool",
        "llm": "llm"
    }
)

builder.add_edge("tool", "llm")
builder.add_edge("llm", "memory")

app = builder.compile()


# =========================
# 🧪 TEST
# =========================
if __name__ == "__main__":
    result = app.invoke({
        "input": "weather in Lagos",
        "memory": [],
        "user_id": "test-user"
    })

    print(result["output"])