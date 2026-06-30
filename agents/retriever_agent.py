from message_schemas import RetrievalRequest, RetrievalResult
from rag.hybrid_retrieval import hybrid_retrieve
from rag.rerank import rerank_query_chunks
from dotenv import load_dotenv
import os
load_dotenv()
TOP_N = int(os.getenv("TOP_N_RERANK"))

def handle_retrieval(req: RetrievalRequest) -> RetrievalResult:
    raw_chunks = hybrid_retrieve(req.user_query)
    ranked_chunks, score_dict = rerank_query_chunks(req.user_query, raw_chunks, TOP_N)
    scores = [score_dict[cid] for cid in ranked_chunks]
    return RetrievalResult(
        msg_id=req.msg_id,
        origin_query=req.user_query,
        chunk_ids=ranked_chunks,
        score_list=scores
    )