"""RAG 检索模块"""

from typing import List, Dict, Any, Optional

from app.rag.config import CONSULTATION_TYPE_COLLECTIONS, RAG_TOP_K, RAG_SIMILARITY_THRESHOLD
from app.rag.embedding import get_vector_store, VectorStore


class RAGRetriever:
    """RAG 检索器"""

    def __init__(self, vector_store: Optional[VectorStore] = None):
        self.vector_store = vector_store or get_vector_store()
        self.top_k = RAG_TOP_K
        self.similarity_threshold = RAG_SIMILARITY_THRESHOLD

    async def retrieve(
        self,
        query: str,
        consultation_type: str = "knowledge",
        top_k: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        检索相关文档
        
        Args:
            query: 查询文本
            consultation_type: 咨询类型
            top_k: 返回数量
            
        Returns:
            检索结果列表
        """
        k = top_k or self.top_k
        
        # 根据咨询类型选择集合
        collection_name = CONSULTATION_TYPE_COLLECTIONS.get(
            consultation_type, 
            CONSULTATION_TYPE_COLLECTIONS["default"]
        )
        
        # 执行向量检索
        results = await self.vector_store.search(
            query=query,
            collection_name=collection_name,
            top_k=k,
        )
        
        # 过滤低相似度结果
        filtered_results = [
            r for r in results 
            if r.get("score", 0) >= self.similarity_threshold
        ]
        
        return filtered_results

    def format_context(self, retrieved_docs: List[Dict[str, Any]]) -> str:
        """
        将检索结果格式化为上下文
        
        Args:
            retrieved_docs: 检索结果列表
            
        Returns:
            格式化的上下文字符串
        """
        if not retrieved_docs:
            return ""
        
        context_parts = []
        context_parts.append("【参考信息】以下是相关的医学知识：\n")
        
        for i, doc in enumerate(retrieved_docs, 1):
            content = doc.get("content", "")
            metadata = doc.get("metadata", {})
            source = metadata.get("source", "未知来源")
            
            context_parts.append(f"{i}. {content}")
            if source:
                context_parts.append(f"   来源: {source}")
            context_parts.append("")
        
        return "\n".join(context_parts)

    def format_sources(self, retrieved_docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        格式化来源信息
        
        Args:
            retrieved_docs: 检索结果列表
            
        Returns:
            来源列表
        """
        sources = []
        for doc in retrieved_docs:
            metadata = doc.get("metadata", {})
            sources.append({
                "title": metadata.get("title", "未知"),
                "source": metadata.get("source", ""),
                "url": metadata.get("url", ""),
                "score": doc.get("score", 0),
            })
        return sources


class MedicalKnowledgeRAG:
    """医学知识 RAG"""

    def __init__(self):
        self.retriever = RAGRetriever()

    async def search(
        self,
        query: str,
        consultation_type: str = "knowledge",
    ) -> Dict[str, Any]:
        """
        搜索医学知识
        
        Args:
            query: 搜索查询
            consultation_type: 咨询类型
            
        Returns:
            包含 context 和 sources 的字典
        """
        retrieved_docs = await self.retriever.retrieve(query, consultation_type)
        
        return {
            "context": self.retriever.format_context(retrieved_docs),
            "sources": self.retriever.format_sources(retrieved_docs),
            "documents": retrieved_docs,
        }


# 全局单例
_medical_rag: Optional[MedicalKnowledgeRAG] = None


def get_medical_rag() -> MedicalKnowledgeRAG:
    """获取医学知识 RAG 单例"""
    global _medical_rag
    if _medical_rag is None:
        _medical_rag = MedicalKnowledgeRAG()
    return _medical_rag
