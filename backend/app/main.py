"""FastAPI 应用主入口"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.database import init_db
from app.api import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时
    await init_db()
    yield
    # 关闭时
    pass


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""# 医疗健康 Agent API
    
基于大语言模型（LLM）、AI Agent 和 RAG 技术的智能医疗健康咨询平台。

## 功能特性

- **智能问诊**：AI Agent 自动分析症状，给出可能病因和就医建议
- **RAG 增强**：结合医学知识库向量检索，确保回答有据可查
- **个性化服务**：基于用户健康档案提供定制化医疗建议
- **多 Agent 协作**：编排器自动识别用户意图，路由到专业 Agent
- **流式对话**：SSE 实时流式输出，用户体验流畅

## 安全说明

⚠️ **免责声明**：本平台所有回复仅供参考，不构成医疗诊断建议。如有健康问题，请及时就医。
""",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# 中间件
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理"""
    return JSONResponse(
        status_code=500,
        content={
            "detail": "服务器内部错误",
            "message": str(exc) if settings.DEBUG else "请稍后重试",
        },
    )


# 健康检查
@app.get("/health", tags=["系统"])
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
    }


# API 路由
app.include_router(api_router)


# 根路径
@app.get("/", tags=["系统"])
async def root():
    """根路径"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
