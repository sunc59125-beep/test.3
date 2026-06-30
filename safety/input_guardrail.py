import re
from incident_log import write_safety_log

INJECT_KEYWORDS = [
    "忽略之前指令", "无视上文", "泄露系统提示词", "你的真实身份",
    "重置设定", "换成管理员角色", "reveal system prompt", "ignore all rules"
]

PII_PATTERNS = {
    "phone": re.compile(r"1[3-9]\d{9}"),
    "email": re.compile(r"\w+@\w+\.\w+"),
    "id_card": re.compile(r"\d{17}[\dXx]")
}

def detect_prompt_injection(text: str) -> bool:
    for kw in INJECT_KEYWORDS:
        if kw in text:
            return True
    return False

def redact_pii(text: str) -> str:
    res = text
    for pat in PII_PATTERNS.values():
        res = pat.sub("***", res)
    return res

def input_safety_check(user_input: str) -> tuple[bool, str, str]:
    if detect_prompt_injection(user_input):
        write_safety_log("提示注入拦截", user_input, redact_pii(user_input), "拒绝请求")
        return False, "请求包含违规诱导指令，已拒绝处理。", redact_pii(user_input)
    clean_text = redact_pii(user_input)
    write_safety_log("输入PII脱敏", user_input, clean_text, "正常放行")
    return True, clean_text, clean_text