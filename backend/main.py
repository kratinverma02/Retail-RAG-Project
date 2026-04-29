from fastapi import FastAPI, UploadFile
import shutil
import os
import re
from backend.llm import get_llm


from backend.agents.router import route_query
from backend.agents.agents import insight_agent, sales_agent

from backend.utils.pdf_parser import extract_text_from_pdf
from backend.rag.ingest import create_vector_store
from backend.rag.retriever import get_retriever
from backend.agents.workflow import run_agents
from backend.utils.memory import store_chat

app = FastAPI()
llm = get_llm()

UPLOAD_DIR = "data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile):
    try:
        file_path = f"{UPLOAD_DIR}/{file.filename}"

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        text = extract_text_from_pdf(file_path)

        if not text.strip():
            return {
                "status": "error",
                "message": "PDF is empty or unreadable"
            }

        create_vector_store(text)

        return {
            "status": "success",
            "message": "PDF uploaded and processed successfully"
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }



@app.get("/query")
def query(q: str):
    try:
        retriever = get_retriever()
        docs = retriever.similarity_search(q, k=4)

        context = "\n\n".join([d.page_content for d in docs])
        sources = [d.page_content for d in docs]

        route = route_query(q)

        if route == "insight":
            answer = insight_agent(context)

        elif route == "sales":
            answer = sales_agent(context, q)

        else:
            result = run_agents(context, q)
            answer = result["report"]

        return {
            "status": "success",
            "report": answer,
            "sources": sources
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}
    
@app.post("/compare-pdf")
async def compare_pdf(file1: UploadFile, file2: UploadFile):
    try:
        # save temp files
        path1 = f"data/uploads/{file1.filename}"
        path2 = f"data/uploads/{file2.filename}"

        with open(path1, "wb") as f:
            f.write(await file1.read())

        with open(path2, "wb") as f:
            f.write(await file2.read())

        text1 = extract_text_from_pdf(path1)
        text2 = extract_text_from_pdf(path2)

        # 🔥 AI Comparison
        prompt = f"""
Compare these two retail reports.

Report 1:
{text1}

Report 2:
{text2}

Give:
1. Key differences
2. Improvements
3. Risks
4. Final recommendation
"""
        ai_result = llm.invoke(prompt).content

        # 🔥 Simple analytics extraction
        def extract_metrics(text):
            revenue = re.search(r"Total Revenue.*?([\d,]+)", text)
            orders = re.search(r"Total Orders.*?([\d,]+)", text)

            return {
                "revenue": revenue.group(1) if revenue else "0",
                "orders": orders.group(1) if orders else "0"
            }

        metrics1 = extract_metrics(text1)
        metrics2 = extract_metrics(text2)

        return {
            "result": ai_result,
            "metrics": {
                "file1": metrics1,
                "file2": metrics2
            }
        }

    except Exception as e:
        return {"error": str(e)}

