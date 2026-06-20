from fastapi import FastAPI
from fastapi import File,UploadFile
from pydantic import BaseModel
import shutil
from agent import agent_executor 
from ingestion import ingest_folder
from fastapi.middleware.cors import CORSMiddleware
import os

app=FastAPI()

app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:3000"] ,allow_methods=["*"],allow_headers=["*"])

class QueryRequest(BaseModel):
    question:str


@app.post("/ingest")
async def ingest_document(file: UploadFile=File(...)):

    with open(f"documents/{file.filename}","wb") as f:
            shutil.copyfileobj(file.file,f)

    ingest_folder()
    return f"Successfully Inserted Document!"


@app.post("/query")
async def query(request: QueryRequest):
     result=agent_executor.invoke({"input":request.question})
     return result["output"]

@app.get("/documents")
async def get_documents():
    results=os.listdir("documents/")
    pdf=[name for name in results if name.endswith(".pdf")]
    if not pdf:
        return []
    return pdf