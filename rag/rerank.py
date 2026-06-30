from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
from hybrid_retrieval import chunk_map
from dotenv import load_dotenv
import os
load_dotenv()

RERANK_MODEL_NAME = "BAAI/bge-reranker-base"
tokenizer = AutoTokenizer.from_pretrained(RERANK_MODEL_NAME)
rerank_model = AutoModelForSequenceClassification.from_pretrained(RERANK_MODEL_NAME)
rerank_model.eval()

def rerank_query_chunks(query: str, chunk_ids: list[str], top_n: int):
    pairs = [(query, chunk_map[cid]["content"]) for cid in chunk_ids]
    inputs = tokenizer(pairs, padding=True, truncation=True, return_tensors="pt", max_length=512)
    with torch.no_grad():
        scores = rerank_model(**inputs).logits.squeeze().float().numpy()
    score_map = dict(zip(chunk_ids, scores))
    sorted_res = sorted(score_map.items(), key=lambda x: x[1], reverse=True)
    return [cid for cid, _ in sorted_res[:top_n]], dict(sorted_res)