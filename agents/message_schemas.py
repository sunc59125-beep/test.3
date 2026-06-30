from pydantic import BaseModel, Field
from typing import List, Optional

class RetrievalRequest(BaseModel):
    msg_id: str
    user_query: str
    user_role: str
    sender: str = "Orchestrator"
    recipient: str = "RetrieverAgent"

class RetrievalResult(BaseModel):
    msg_id: str
    origin_query: str
    chunk_ids: List[str]
    score_list: List[float]
    sender: str = "RetrieverAgent"
    recipient: str = "Orchestrator"

class SynthesisRequest(BaseModel):
    msg_id: str
    query: str
    valid_chunks: List[str]
    sender: str = "Orchestrator"
    recipient: str = "SynthesizerAgent"

class SynthesisResult(BaseModel):
    msg_id: str
    draft_answer: str
    sender: str = "SynthesizerAgent"
    recipient: str = "Orchestrator"

class SafetyVerdict(BaseModel):
    msg_id: str
    is_approved: bool
    feedback: Optional[str]
    need_regen: bool
    sender: str = "SafetyReviewerAgent"
    recipient: str = "Orchestrator"