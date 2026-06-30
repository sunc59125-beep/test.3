from dotenv import load_dotenv
import os
load_dotenv()

# 选型理由：600token适配企业制度/技术文档，120重叠避免语义断裂
# 过小易拆分完整语义，过大冗余信息过多
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP"))