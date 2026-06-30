from agents.orchestrator import Orchestrator

def main():
    bot = Orchestrator()
    print("===== 企业内部知识助手（多智能体+RAG+安全防护）=====")
    print("输入 quit 退出\n")
    while True:
        user_q = input("请输入提问：")
        if user_q.lower() == "quit":
            break
        res = bot.run_pipeline(user_q, user_role="staff")
        print(f"\n最终回答：\n{res}\n")

if __name__ == "__main__":
    main()