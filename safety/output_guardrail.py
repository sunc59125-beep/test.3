from input_guardrail import redact_pii
from dual_llm_judge import dual_llm_grounding_check

def output_pii_filter(answer: str) -> str:
    return redact_pii(answer)

def full_output_check(draft_answer: str) -> tuple[bool, str]:
    clean_ans = output_pii_filter(draft_answer)
    ok, reason = dual_llm_grounding_check(clean_ans)
    return ok, reason