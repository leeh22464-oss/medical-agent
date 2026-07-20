"""向量化服务"""

from typing import List, Optional, Dict, Any
import chromadb
from chromadb.config import Settings as ChromaSettings

from app.core.config import settings


class EmbeddingService:
    """向量化服务"""

    def __init__(self):
        self.embedding_model = settings.EMBEDDING_MODEL
        self.embedding_dimensions = settings.EMBEDDING_DIMENSIONS
        self._init_chroma_client()

    def _init_chroma_client(self):
        """初始化 ChromaDB 客户端"""
        try:
            self.chroma_client = chromadb.HttpClient(
                host=settings.CHROMADB_HOST,
                port=settings.CHROMADB_PORT,
                settings=ChromaSettings(
                    chroma_client_auth_provider="chromadb.auth.token.TokenAuthClientProvider",
                    chroma_client_auth_credentials="dummy-token",
                )
            )
        except Exception as e:
            # 如果连接失败，使用本地模式
            self.chroma_client = chromadb.PersistentClient(path="./chroma_db")

    async def get_embedding(self, text: str) -> List[float]:
        """获取文本的向量表示"""
        # 使用 OpenAI Embedding API
        if settings.EMBEDDING_PROVIDER == "openai" and settings.OPENAI_API_KEY:
            return await self._get_openai_embedding(text)
        else:
            # 回退到模拟向量
            return self._get_mock_embedding(text)

    async def _get_openai_embedding(self, text: str) -> List[float]:
        """使用 OpenAI API 获取向量"""
        import openai
        
        client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        response = client.embeddings.create(
            model=self.embedding_model,
            input=text,
        )
        return response.data[0].embedding

    def _get_mock_embedding(self, text: str) -> List[float]:
        """生成模拟向量（用于测试）"""
        import hashlib
        import numpy as np
        
        # 基于文本生成确定性伪随机向量
        text_hash = hashlib.md5(text.encode()).digest()
        np.random.seed(int.from_bytes(text_hash[:4], 'little'))
        return np.random.randn(self.embedding_dimensions).tolist()

    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """批量获取向量"""
        return [await self.get_embedding(text) for text in texts]


class VectorStore:
    """向量存储"""

    def __init__(self, embedding_service: EmbeddingService):
        self.embedding_service = embedding_service
        self.chroma_client = embedding_service.chroma_client

    def get_or_create_collection(self, name: str):
        """获取或创建集合"""
        return self.chroma_client.get_or_create_collection(
            name=name,
            metadata={"description": f"Medical knowledge collection: {name}"}
        )

    async def search(
        self,
        query: str,
        collection_name: str = "medical_knowledge",
        top_k: int = 5,
    ) -> List[Dict[str, Any]]:
        """向量检索"""
        collection = self.get_or_create_collection(collection_name)
        
        # 获取查询向量
        query_embedding = await self.embedding_service.get_embedding(query)
        
        # 执行检索
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )
        
        # 格式化结果
        formatted_results = []
        if results and results.get("documents"):
            for i, doc in enumerate(results["documents"][0]):
                formatted_results.append({
                    "content": doc,
                    "metadata": results["metadatas"][0][i] if results.get("metadatas") else {},
                    "distance": results["distances"][0][i] if results.get("distances") else 0,
                    "score": 1 - results["distances"][0][i] if results.get("distances") else 1,
                })
        
        return formatted_results

    async def add_document(
        self,
        collection_name: str,
        document: str,
        metadata: Dict[str, Any],
        document_id: Optional[str] = None,
    ):
        """添加文档"""
        collection = self.get_or_create_collection(collection_name)
        
        if document_id is None:
            import uuid
            document_id = str(uuid.uuid4())
        
        collection.add(
            documents=[document],
            metadatas=[metadata],
            ids=[document_id],
        )
        
        return document_id

    async def delete_document(self, collection_name: str, document_id: str):
        """删除文档"""
        collection = self.get_or_create_collection(collection_name)
        collection.delete(ids=[document_id])


# 全局单例
_embedding_service: Optional[EmbeddingService] = None
_vector_store: Optional[VectorStore] = None


def get_embedding_service() -> EmbeddingService:
    """获取向量化服务单例"""
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service


def get_vector_store() -> VectorStore:
    """获取向量存储单例"""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore(get_embedding_service())
    return _vector_store
