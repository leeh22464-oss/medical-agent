"""RAG 配置"""

from app.core.config import settings


# RAG 配置常量
RAG_COLLECTION_NAME = "medical_knowledge"
RAG_TOP_K = settings.RAG_TOP_K
RAG_SIMILARITY_THRESHOLD = settings.RAG_SIMILARITY_THRESHOLD

# 咨询类型到向量化查询的映射
CONSULTATION_TYPE_COLLECTIONS = {
    "symptom": "medical_symptoms",
    "drug": "drug_information",
    "report": "health_reports",
    "lifestyle": "health_lifestyle",
    "knowledge": "medical_knowledge",
    "default": "medical_knowledge",
}
