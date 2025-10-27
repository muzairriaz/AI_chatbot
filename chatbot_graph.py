from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver
from langchain.chat_models import init_chat_model
import os

os.environ["GOOGLE_API_KEY"] = "INSERT API CODE HERE"  #insert your api code
llm = init_chat_model("gemini-2.5-flash", model_provider="google_genai")

class ChatState(TypedDict):
    input: str
    output: str
    history: str


# Node: handles chat logic
def chatbot_node(state: ChatState):
    user_message = state["input"]
    history = state.get("history", "")

    prompt = f"Conversation so far:\n{history}\nUser: {user_message}\nAI:"
    response = llm.invoke(prompt)

    # Update history
    new_history = f"{history}\nUser: {user_message}\nAI: {response.content}"

    return {"output": response.content, "history": new_history}


# Build graph
graph = StateGraph(ChatState)
graph.add_node("chatbot", chatbot_node)
graph.add_edge(START, "chatbot")
graph.add_edge("chatbot", END)

chatbot_graph = graph.compile()


# Function to call chatbot
def get_bot_response(user_input: str):
    try:
        result = chatbot_graph.invoke({"input": user_input, "history": ""})
        return result["output"]
    except Exception as e:
        print("❌ Error:", e)
        return f"Error: {e}"