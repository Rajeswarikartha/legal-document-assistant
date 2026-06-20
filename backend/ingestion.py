import os
from pathlib import Path
import pypdf
from langchain.text_splitter import RecursiveCharacterTextSplitter
import chromadb
import ollama

def load_pdf(path):
    reader= pypdf.PdfReader(path)
    pages=[]
    for i,page in enumerate(reader.pages):
        page_data={}
        page_data["text"]=page.extract_text()
        page_data["page"]=i
        page_data["source"]=Path(path).name
        pages.append(page_data)
    return pages

def chunk_documents(pages):
    splitter=RecursiveCharacterTextSplitter(chunk_size=1000,chunk_overlap=150)
    chunks=[]
    for page in pages:
        chunks_page=splitter.split_text(page["text"])
        for chunk in chunks_page:
            chunk_data={}
            chunk_data["text"]=chunk
            chunk_data["page"]=page["page"]
            chunk_data["source"]=page["source"]
            chunks.append(chunk_data)
    return chunks

def index_documents(chunks,collection_name):
    client=chromadb.PersistentClient(path="vectorstore")
    collection=client.get_or_create_collection(collection_name)
    embeddings=[]
    metadatas=[]
    documents=[]
    ids=[]
    for i,chunk in enumerate(chunks):
        response=ollama.embeddings(
            model="nomic-embed-text",prompt=chunk["text"]
        )
        embeddings.append(response["embedding"])
        metadata={}
        metadata["page"]=chunk["page"]
        metadata["source"]=chunk["source"]
        metadatas.append(metadata)
        documents.append(chunk["text"])
        ids.append(str(i))
    collection.add(documents=documents,embeddings=embeddings,metadatas=metadatas,ids=ids)
    return collection

def ingest_folder(folder_path="documents"):
    folder=Path(folder_path)
    pdf_files=list(folder.glob("*.pdf"))

    if not pdf_files:
        print(f"No pdfs are found in documents folder")
        return
    for pdf_path in pdf_files:
        print(f"Ingesting {pdf_path.name}....")
        pages=load_pdf(pdf_path)
        chunks=chunk_documents(pages=pages)
        index_documents(chunks,"legal-docs")
        print(f"Done — {len(chunks)} chunks indexed from {pdf_path.name}")

if __name__=="__main__":
    ingest_folder()





