from loguru import logger
from datetime import datetime

logger.add("safety_log.json", format="{message}", serialize=True)

def write_safety_log(rule: str, raw_input: str, redacted_input: str, decision: str):
    log_data = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "trigger_rule": rule,
        "original_input": raw_input,
        "redacted_input": redacted_input,
        "final_decision": decision
    }
    logger.info(log_data)