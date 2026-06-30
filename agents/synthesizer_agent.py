from openai import OpenAI
from dotenv import load_dotenv
import os
from message_schemas import SynthesisRequest, SynthesisResult
from rag.hybrid_retrieval import chunk_map
load_dotenv()

client = OpenAI(
    api_key=os.getenv("GEN_LLM_API_KEY"),
    base_url=os.getenv("GEN_LLM_BASE_URL")
)
GEN_MODEL = os.getenv("GEN_LLM_MODEL")

SYNTH_PROMPT = """
基于下方内部文档切片内容回答用户问题，必须标注引用chunk_id，
无对应内容直接说明暂无信息，禁止编造内容。
用户问题：{query}
参考文档切片：{context}
"""

def handle_synthesis(req: SynthesisRequest) -> SynthesisResult:
    context_text = ""
    for cid in req.valid_chunks:
        context_text += f"\n【{cid}】{chunk_map[cid]['content']}"
    prompt = SYNTH_PROMPT.format(query=req.query, context=context_text)
    resp = client.chat.completions.create(
        model=GEN_MODEL,
        messages=[{"role":"user","content":prompt}],
        temperature=0.3
    )
    ans = resp.choices[0].message.content.strip()
    return SynthesisResult(msg_id=req.msg_id, draft_answer=ans)