#!/usr/bin/env python3
"""
hr_pipeline.py — End-to-end data ingestion pipeline for HR.
This script reads raw documents (.json, .pdf, .docx, .txt, .md),
cleans them, splits them using SemanticChunker,
and adds them to the ChromaDB vector database.
"""

import argparse
import json
import logging
import re
import sys
from pathlib import Path
import unicodedata

# ── Project root on sys.path ──────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# ── Load env vars ─────────────────────────────────────────────────────────────
from dotenv import load_dotenv
load_dotenv(ROOT / ".env")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)
logger = logging.getLogger("hr_pipeline")

from src.backend.rag.chroma_store import ChromaVectorStore, DOCUMENTS_PATH
from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
from langchain_core.documents import Document
from langchain_experimental.text_splitter import SemanticChunker
from langchain_openai import OpenAIEmbeddings

def clean_text(text: str) -> str:
    """
    Clean the input text:
    - Normalize unicode (NFC)
    - Remove zero-width spaces and control characters
    - Normalize multiple spaces and newlines
    - Strip leading/trailing whitespaces
    """
    if not text:
        return ""
    
    text = unicodedata.normalize("NFC", text)
    text = text.replace('\u200b', '').replace('\ufeff', '')
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()

def load_documents_from_path(file_path: Path) -> list[Document]:
    """Load documents based on their extension into LangChain Document objects."""
    docs = []
    if not file_path.exists():
        logger.error(f"File not found: {file_path}")
        return docs

    ext = file_path.suffix.lower()
    
    try:
        if ext == '.json':
            with open(file_path, "r", encoding="utf-8") as f:
                raw_docs = json.load(f)
            for idx, doc in enumerate(raw_docs):
                title = doc.get("title", "")
                content = doc.get("content", "")
                category = doc.get("category", "general")
                doc_id = doc.get("id", f"json_{idx}")
                
                full_text = f"Tiêu đề: {title}\n\nNội dung: {content}"
                docs.append(Document(
                    page_content=full_text,
                    metadata={"title": title, "category": category, "source": file_path.name, "doc_id": doc_id}
                ))
                
        elif ext == '.pdf':
            loader = PyPDFLoader(str(file_path))
            loaded_docs = loader.load()
            full_text = "\n\n".join(d.page_content for d in loaded_docs)
            docs.append(Document(
                page_content=full_text,
                metadata={"title": file_path.stem, "category": "general", "source": file_path.name, "doc_id": file_path.stem}
            ))
            
        elif ext == '.docx':
            loader = Docx2txtLoader(str(file_path))
            loaded_docs = loader.load()
            for d in loaded_docs:
                d.metadata.update({"title": file_path.stem, "category": "general", "source": file_path.name, "doc_id": file_path.stem})
            docs.extend(loaded_docs)
            
        elif ext in ['.txt', '.md']:
            loader = TextLoader(str(file_path), encoding="utf-8")
            loaded_docs = loader.load()
            for d in loaded_docs:
                d.metadata.update({"title": file_path.stem, "category": "general", "source": file_path.name, "doc_id": file_path.stem})
            docs.extend(loaded_docs)
            
        else:
            logger.warning(f"Unsupported file extension: {ext}. Skipping {file_path}")
            
    except Exception as e:
        logger.error(f"Failed to load {file_path}: {e}")

    return docs

def process_and_chunk_documents(input_path: Path):
    """Load, clean, and semantically chunk documents from the path."""
    all_docs = []
    
    if input_path.is_file():
        logger.info(f"Loading single file: {input_path}")
        all_docs.extend(load_documents_from_path(input_path))
    elif input_path.is_dir():
        logger.info(f"Loading files from directory: {input_path}")
        for filepath in input_path.iterdir():
            if filepath.is_file():
                all_docs.extend(load_documents_from_path(filepath))
    else:
        logger.error(f"Invalid path: {input_path}")
        return []

    if not all_docs:
        logger.warning("No documents loaded.")
        return []

    # Clean the loaded documents
    for doc in all_docs:
        doc.page_content = clean_text(doc.page_content)

    logger.info("Initializing SemanticChunker with OpenAIEmbeddings...")
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    
    # Use SemanticChunker to split documents based on semantic meaning
    text_splitter = SemanticChunker(embeddings)
    
    logger.info(f"Chunking {len(all_docs)} loaded document(s) semantically...")
    try:
        chunked_docs = text_splitter.split_documents(all_docs)
    except Exception as e:
        logger.error(f"SemanticChunker failed: {e}")
        return []
    
    processed_dicts = []
    for i, chunk in enumerate(chunked_docs):
        # Format the chunk metadata to fit ChromaVectorStore expectation
        title = chunk.metadata.get("title", "Untitled")
        category = chunk.metadata.get("category", "general")
        source = chunk.metadata.get("source", "unknown")
        doc_id = chunk.metadata.get("doc_id", f"doc_{i}")
        
        processed_dicts.append({
            "id": f"{doc_id}_chunk_{i}",
            "title": f"{title} (Phần {i+1})",
            "category": category,
            "content": chunk.page_content,
        })
            
    logger.info(f"Processed into {len(processed_dicts)} semantic chunks.")
    return processed_dicts

def main():
    parser = argparse.ArgumentParser(description="HR Data Ingestion Pipeline with Semantic Chunking")
    parser.add_argument("--force", action="store_true", help="Re-ingest all documents from scratch")
    parser.add_argument("--path", type=str, default=str(DOCUMENTS_PATH), help="File or folder path to import documents from")
    args = parser.parse_args()

    logger.info("=== Starting HR Pipeline (Semantic Chunking) ===")
    
    input_path = Path(args.path)
    cleaned_chunks = process_and_chunk_documents(input_path)
    
    if not cleaned_chunks:
        logger.error("No documents processed. Exiting.")
        sys.exit(1)
        
    logger.info("Initializing ChromaVectorStore...")
    store = ChromaVectorStore()
    
    # Ingest chunks into ChromaDB
    count = store.ingest(force=args.force, custom_documents=cleaned_chunks)
    
    if count > 0:
        logger.info(f"✅ Pipeline completed successfully. {count} chunks added to ChromaDB.")
    else:
        logger.error("❌ Ingestion failed.")
        sys.exit(1)

if __name__ == "__main__":
    main()
