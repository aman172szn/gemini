from fastapi import FastAPI, Request
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import yt_dlp
import assemblyai as aai
import os
import uuid
from langchain_community.llms import Together
from langchain.vectorstores import Chroma
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.document_loaders import TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA

app = FastAPI()

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Set your API keys here
ASSEMBLYAI_API_KEY = "bc4d008ce5cf49e486a78aeb91123720"
TOGETHER_API_KEY = "a542d584c4eea63a96a64ad0dc39196b318ba4ea43026cc574ff19e6c6fc1955"
os.environ["TOGETHER_API_KEY"] = TOGETHER_API_KEY
aai.settings.api_key = ASSEMBLYAI_API_KEY

class QARequest(BaseModel):
    youtube_url: str
    question: str

@app.post("/ask")
async def ask_video_qa(data: QARequest):
    # Step 1: Download audio
    unique_id = str(uuid.uuid4())
    output_file = f"downloaded_audio_{unique_id}"
    final_audio_file = f"{output_file}.mp3"
    transcript_file = f"transcript_{unique_id}.txt"
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': output_file,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([data.youtube_url])

    # Step 2: Transcribe audio
    config = aai.TranscriptionConfig(speech_model=aai.SpeechModel.best)
    transcript = aai.Transcriber(config=config).transcribe(final_audio_file)
    if transcript.status == "error":
        return {"error": transcript.error}
    transcript_text = transcript.text
    with open(transcript_file, "w", encoding="utf-8") as file:
        file.write(transcript_text)

    # Step 3: Build RAG pipeline
    loader = TextLoader(transcript_file)
    documents = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)
    chunks = text_splitter.split_documents(documents)
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vectorstore = Chroma.from_documents(chunks, embeddings, persist_directory="db")
    llm = Together(model="mistralai/Mistral-7B-Instruct-v0.1", temperature=0.7)
    retriever = vectorstore.as_retriever()
    rag_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        return_source_documents=True
    )

    # Step 4: Answer question
    result = rag_chain(data.question)
    return {
        "answer": result["result"],
        "sources": [doc.page_content for doc in result["source_documents"]]
    }

@app.get("/")
def root():
    return {"message": "Video Q&A backend is running."}
