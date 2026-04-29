from langchain_groq import ChatGroq
from backend.utils.memory import get_history
import os
from backend.llm import get_llm
from dotenv import load_dotenv

load_dotenv()

llm = get_llm()

def retrieval_agent(context, query):

    # 🔥 FORCE ANSWERING MODE
    prompt = f"""
You are a strict retail assistant.

Answer ONLY from context.

Context:
{context}

Question:
{query}

Rules:
- If answer exists → give clear answer
- If partial → infer carefully
- Never say empty response

Answer:
"""
    return llm.invoke(prompt).content


def understanding_agent(text):
    return llm.invoke(f"Explain simply:\n{text}").content


def decision_agent(text):
    return llm.invoke(f"What should user do?\n{text}").content


def report_agent(text):
    return text

def build_history_text():
    history = get_history()
    return "\n".join([f"Q: {h['query']}\nA: {h['response']}" for h in history])

def insight_agent(context):
    prompt = f"""
You are a retail business analyst.

Analyze this document and give:

- Key insights
- Risks
- Opportunities
- Suggestions

Context:
{context}
"""
    return llm.invoke(prompt).content

def sales_agent(context, query):
    prompt = f"""
You are a retail sales analyst.

Analyze the data and answer:

{query}

Context:
{context}

Give numerical + business insights.
"""
    return llm.invoke(prompt).content

