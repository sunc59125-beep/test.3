import json
import numpy as np
from hybrid_retrieval import hybrid_retrieve

def calc_recall_at_k(retrieved: list, ground_truth: list, k: int) -> float:
    hit = len(set(retrieved[:k]) & set(ground_truth))
    return hit / len(ground_truth) if ground_truth else 0.0

def calc_mrr(retrieved: list, ground_truth: list) -> float:
    for idx, cid in enumerate(retrieved):
        if cid in ground_truth:
            return 1.0 / (idx + 1)
    return 0.0

def run_retrieval_eval(eval_path: str = "./eval/labeled_qa.json"):
    with open(eval_path, "r", encoding="utf-8") as f:
        eval_data = json.load(f)
    recall5_list = []
    mrr_list = []
    for item in eval_data:
        q = item["query"]
        gt = item["gt_chunk_ids"]
        ret = hybrid_retrieve(q)
        recall5_list.append(calc_recall_at_k(ret, gt, 5))
        mrr_list.append(calc_mrr(ret, gt))
    avg_recall5 = np.mean(recall5_list)
    avg_mrr = np.mean(mrr_list)
    print(f"平均Recall@5: {avg_recall5:.4f}")
    print(f"平均MRR: {avg_mrr:.4f}")
    return avg_recall5, avg_mrr

if __name__ == "__main__":
    run_retrieval_eval()