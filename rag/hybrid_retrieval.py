import json
import faiss
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv
import os
load_dotenv()

EMBED_MODEL = SentenceTransformer(os.getenv("EMBED_MODEL_NAME"))
VECTOR_DB_PATH = os.getenv("VECTOR_STORE_PATH")
TOP_K = int(os.getenv("TOP_K_RETRIEVE"))

def load_store():
    idx = faiss.read_index(os.path.join(VECTOR_DB_PATH, "faiss.index"))
    with open(os.path.join(VECTOR_DB_PATH, "chunk_meta.json"), "r", encoding="utf-8") as f:
        data = json.load(f)
    return idx, data["map"], data["ids"]

faiss_idx, chunk_map, all_cids = load_store()
all_texts = [chunk_map[c]["content"] for c in all_cids]
bm25 = BM25Okapi([t.split() for t in all_texts])

def dense_search(query: str, topk: int = TOP_K) -> list[str]:
    q_emb = EMBED_MODEL.encode([query])
    _, indices = faiss_idx.search(np.array(q_emb), topk)
    return [all_cids[i] for i in indices[0]]

def sparse_bm25_search(query: str, topk: int = TOP_K) -> list[str]:
    tokens = query.split()
    scores = bm25.get_scores(tokens)
    top_idx = np.argsort(scores)[::-1][:topk]
    return [all_cids[i] for i in top_idx]

# RRF倒数秩融合：兼顾语义+关键词，适配企业术语/缩写检索
def rrf_fuse(list_a: list[str], list_b: list[str], k=60) -> list[str]:
    score_dict = {}
    for rank, cid in enumerate(list_a):
        score_dict[cid] = score_dict.get(cid, 0) + 1 / (rank + k)
    for rank, cid in enumerate(list_b):
        score_dict[cid] = score_dict.get(cid, 0) + 1 / (rank + k)
    sorted_items = sorted(score_dict.items(), key=lambda x: x[1], reverse=True)
    return [i[0] for i in sorted_items]

def hybrid_retrieve(query: str) -> list[str]:
    d_res = dense_search(query)
    s_res = sparse_bm25_search(query)
    return rrf_fuse(d_res, s_res)