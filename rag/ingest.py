import os
import json
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
import faiss
from chunk_config import CHUNK_SIZE, CHUNK_OVERLAP
from dotenv import load_dotenv
load_dotenv()

EMBED_MODEL = SentenceTransformer(os.getenv("EMBED_MODEL_NAME"))
VECTOR_DB_PATH = os.getenv("VECTOR_STORE_PATH")

chunk_meta_map = {}
faiss_index = None

def split_text(text: str) -> list[str]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "，", " "]
    )
    return splitter.split_text(text)

def ingest_corpus(corpus_dir: str = "./corpus"):
    global faiss_index
    all_chunks = []
    chunk_ids = []
    idx = 0

    for file in Path(corpus_dir).rglob("*.md"):
        with open(file, "r", encoding="utf-8") as f:
            content = f.read().strip()
        if not content:
            continue
        chunks = split_text(content)
        for ck in chunks:
            cid = f"chunk_{idx}"
            chunk_meta_map[cid] = {
                "content": ck,
                "source": str(file),
                "role_level": "staff"
            }
            all_chunks.append(ck)
            chunk_ids.append(cid)
            idx += 1

    embeds = EMBED_MODEL.encode(all_chunks)
    dim = embeds.shape[1]
    faiss_index = faiss.IndexFlatL2(dim)
    faiss_index.add(embeds)

    os.makedirs(VECTOR_DB_PATH, exist_ok=True)
    faiss.write_index(faiss_index, os.path.join(VECTOR_DB_PATH, "faiss.index"))
    save_data = {"map": chunk_meta_map, "ids": chunk_ids}
    with open(os.path.join(VECTOR_DB_PATH, "chunk_meta.json"), "w", encoding="utf-8") as f:
        json.dump(save_data, f, ensure_ascii=False, indent=2)
    print(f"文档入库完成，总切片数量：{len(all_chunks)}")

if __name__ == "__main__":
    ingest_corpus()