from message_schemas import SynthesisResult, SafetyVerdict
from safety.output_guardrail import full_output_check

def handle_safety_review(draft: SynthesisResult) -> SafetyVerdict:
    ok, reason = full_output_check(draft.draft_answer)
    if ok:
        return SafetyVerdict(
            msg_id=draft.msg_id,
            is_approved=True,
            feedback=None,
            need_regen=False
        )
    return SafetyVerdict(
        msg_id=draft.msg_id,
        is_approved=False,
        feedback=reason,
        need_regen=True
    )