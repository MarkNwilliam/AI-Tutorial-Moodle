"""
RAG SYSTEM FOR DOCUMENT RETRIEVAL ONLY
No LLMs. No OpenAI. Embeddings + similarity search only.
"""

import os

# 🚀 Disable progress bars to avoid BrokenPipeError when piping output
os.environ["TQDM_DISABLE"] = "1"
try:
    import transformers.utils.logging as tf_logging
    tf_logging.disable_progress_bar()
except ImportError:
    pass

from llama_index.core import (
    VectorStoreIndex,
    SimpleDirectoryReader,
    Document,
    Settings,
)
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

import chromadb
from chromadb.config import Settings as ChromaSettings


class DocumentRAG:
    """Pure embedding-based document retrieval"""

    def __init__(self):
        print("🔧 Initializing RAG system (retrieval-only)...")

        # 🔒 Force local embeddings (NO fallback)
        embed_model = HuggingFaceEmbedding(
            model_name="BAAI/bge-small-en-v1.5"
        )

        Settings.embed_model = embed_model
        Settings.llm = None  # 🚫 VERY IMPORTANT: disable LLMs
        Settings.chunk_size = 512
        Settings.chunk_overlap = 50

        # Chroma client (optional, but fine)
        self.chroma_client = chromadb.Client(
            ChromaSettings(
                anonymized_telemetry=False,
                is_persistent=False,
            )
        )

        self.index = None
        print("✅ RAG system ready (embeddings only)")

    def load_documents(self, file_paths):
        documents = []

        for file_path in file_paths:
            print(f"📄 Loading: {os.path.basename(file_path)}")

            if file_path.endswith(".txt"):
                with open(file_path, "r", encoding="utf-8") as f:
                    documents.append(
                        Document(
                            text=f.read(),
                            metadata={"source": file_path},
                        )
                    )

            elif file_path.endswith(".pdf"):
                reader = SimpleDirectoryReader(input_files=[file_path])
                documents.extend(reader.load_data())

            elif file_path.endswith(".docx"):
                try:
                    import docx

                    doc = docx.Document(file_path)
                    content = "\n\n".join(
                        p.text for p in doc.paragraphs if p.text.strip()
                    )
                    documents.append(
                        Document(
                            text=content,
                            metadata={"source": file_path},
                        )
                    )
                except ImportError:
                    print("⚠️ python-docx not installed")

        print(f"✅ Loaded {len(documents)} documents")
        return documents

    def create_index(self, documents):
        print("🔍 Creating vector index...")

        parser = SentenceSplitter(
            chunk_size=512,
            chunk_overlap=50,
        )

        nodes = parser.get_nodes_from_documents(documents)
        print(f"📝 Created {len(nodes)} chunks")

        self.index = VectorStoreIndex(nodes)
        print("✅ Index created (no LLM involved)")
        return self.index

    def query(self, question, top_k=5):
        """
        Returns top-k most similar chunks (NO generation)
        """
        if not self.index:
            return []

        retriever = self.index.as_retriever(
            similarity_top_k=top_k
        )

        results = retriever.retrieve(question)

        return [
            {
                "score": round(r.score, 4),
                "text": r.node.text,
                "source": r.node.metadata.get("source"),
            }
            for r in results
        ]
