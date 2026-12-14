from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, File, HTTPException, UploadFile  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from . import rag  # noqa: E402

app = FastAPI(title="AI Document Q&A Assistant")
app.add_middleware(
    CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"]
)


class Question(BaseModel):
    question: str


@app.get("/documents")
def documents():
    return {"documents": rag.list_documents()}


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    data = await file.read()
    n = rag.add_document(file.filename, data)
    if n == 0:
        raise HTTPException(400, "No readable text found in file")
    return {"filename": file.filename, "chunks": n}


@app.post("/ask")
def ask(body: Question):
    if not body.question.strip():
        raise HTTPException(400, "Question is empty")
    return rag.answer(body.question)
