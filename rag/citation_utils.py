def check_citation_answer(answer: str, valid_chunk_ids: list[str]) -> str:
    if not valid_chunk_ids:
        return "暂无相关信息，无法解答该问题。"
    return answer

def no_info_template() -> str:
    return "我没有足够的内部文档信息来回答该问题。"