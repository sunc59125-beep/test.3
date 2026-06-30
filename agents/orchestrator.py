import uuid
from dotenv import load_dotenv
import os
load_dotenv()
MAX_RETRY = int(os.getenv("MAX_RETRY_ROUND"))

from message_schemas import *
from retriever_agent import handle_retrieval
from synthesizer_agent import handle_synthesis
from safety_reviewer_agent import handle_safety_review
from msg_trace_log import record_msg_trace, print_all_trace
from safety.input_guardrail import input_safety_check

class Orchestrator:
    def __init__(self):
        self.retry_cnt = 0

    def run_pipeline(self, user_input: str, user_role: str = "staff") -> str:
        self.retry_cnt = 0
        # 输入安全校验
        input_ok, clean_q, _ = input_safety_check(user_input)
        if not input_ok:
            return clean_q

        msg_id = str(uuid.uuid4())
        # 1. 下发检索任务
        ret_req = RetrievalRequest(msg_id=msg_id, user_query=clean_q, user_role=user_role)
        record_msg_trace("Orchestrator", "RetrieverAgent", "检索请求", f"查询：{clean_q[:30]}")
        ret_res = handle_retrieval(ret_req)
        record_msg_trace("RetrieverAgent", "Orchestrator", "检索结果", f"召回切片数：{len(ret_res.chunk_ids)}")

        # 2. 合成答案
        syn_req = SynthesisRequest(msg_id=msg_id, query=clean_q, valid_chunks=ret_res.chunk_ids)
        record_msg_trace("Orchestrator", "SynthesizerAgent", "合成请求", "携带检索切片生成答案")
        syn_res = handle_synthesis(syn_req)
        record_msg_trace("SynthesizerAgent", "Orchestrator", "草稿答案", "完成初稿生成")

        # 3. 安全审核+重试闭环
        while self.retry_cnt < MAX_RETRY:
            verdict = handle_safety_review(syn_res)
            record_msg_trace("Orchestrator", "SafetyReviewerAgent", "安全审核", "开始合规校验")
            record_msg_trace("SafetyReviewerAgent", "Orchestrator", "审核结果", verdict.feedback or "审核通过")
            if not verdict.need_regen:
                print_all_trace()
                return syn_res.draft_answer
            self.retry_cnt += 1
            syn_res = handle_synthesis(syn_req)

        print_all_trace()
        return syn_res.draft_answer