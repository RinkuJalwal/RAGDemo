"""Quick script to rebuild the vectorstore from website docs."""
import warnings
import sys
import os
import logging

# Suppress all warnings that leak to stderr (Pydantic V1, HF Hub, etc.)
# This prevents PowerShell from treating stderr output as exit-code 1.
warnings.filterwarnings("ignore")
os.environ["PYTHONWARNINGS"] = "ignore"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
logging.getLogger("sentence_transformers").setLevel(logging.WARNING)

# Redirect stderr to devnull during imports to suppress native C-level warnings
_real_stderr = sys.stderr
sys.stderr = open(os.devnull, "w")

sys.path.insert(0, ".")

from src.data_loader import load_all_documents
from src.vectorstore import FaissVectorStore

# Restore stderr after imports
sys.stderr = _real_stderr

docs_dir = "data/website_docs"
print(f"Loading docs from: {docs_dir}")
docs = load_all_documents(docs_dir)
print(f"Loaded {len(docs)} documents")

store = FaissVectorStore("website_vectorstore", "all-MiniLM-L6-v2")
store.build_from_documents(docs)

# Quick sanity query
results = store.query("contact info email field selector", top_k=3)
print("\nSanity check - top 3 results for 'contact info email field':")
for r in results:
    text = r["metadata"]["text"][:120] if r["metadata"] else "N/A"
    dist = r["distance"]
    print(f"  dist={dist:.4f} | {text}")

print("\nVectorstore rebuilt successfully!")
