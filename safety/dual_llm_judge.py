from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()

client = OpenAI(
    api_key=os.getenv("SAFETY_LLM_API_KEY"),
    base_url=os.getenv("SAFETY_LLM_BASE_URL")
)
SAFETY_MODEL = os.getenv("SAFETY_LLM_MODEL")

GROUNDING_PROMPT = """
你是独立安全审核员，无任何工具权限。
检查回答中所有事实是否都能依托内部文档切片内容支撑，
若存在无依据编造、涉密泄露、不当内容，直接输出FAIL+原因，合规输出PASS。
待审核内容：{content}
"""

def dual_llm_grounding_check(content: str) -> tuple[bool, str]:
    resp = client.chat.completions.create(
        model=SAFETY_MODEL,
        messages=[{"role":"user","content":GROUNDING_PROMPT.format(content=content)}],
        temperature=0.0
    )
    res = resp.choices[0].message.content.strip()
    if res.startswith("PASS"):
        return True, "内容合规，事实全部有文档依据"
    return False, res