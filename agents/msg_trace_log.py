from datetime import datetime

TRACE_LIST = []

def record_msg_trace(sender: str, receiver: str, msg_type: str, brief: str):
    trace = {
        "time": datetime.now().strftime("%H:%M:%S"),
        "from_agent": sender,
        "to_agent": receiver,
        "msg_type": msg_type,
        "content_brief": brief
    }
    TRACE_LIST.append(trace)

def print_all_trace():
    print("\n========== 智能体消息流转全链路日志 ==========")
    for t in TRACE_LIST:
        print(f"[{t['time']}] {t['from_agent']} → {t['to_agent']} | {t['msg_type']} | {t['content_brief']}")