# Medical Health Agent - 智能医疗健康咨询平台

基于大语言模型（LLM）、AI Agent 和 RAG 技术的智能医疗健康咨询平台。

## 核心功能

- **智能问诊**：AI Agent 自动分析症状，给出可能病因和就医建议
- **RAG 增强**：结合医学知识库向量检索，确保回答有据可查
- **个性化服务**：基于用户健康档案提供定制化医疗建议
- **多 Agent 协作**：编排器自动识别用户意图，路由到专业 Agent
- **流式对话**：SSE 实时流式输出，用户体验流畅

## 快速开始

### 环境要求

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- PostgreSQL 16
- Redis 7.x

### 1. 克隆并配置

```bash
# 克隆项目
git clone <repository-url>
cd medical-agent

# 复制环境变量配置
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

### 2. 启动基础设施

```bash
docker-compose up -d postgres redis chromadb
```

### 3. 启动后端

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 4. 启动前端

```bash
cd frontend
npm install
npm run dev
```

### 5. 访问应用

- 前端应用：http://localhost:5173
- 后端 API：http://localhost:8000
- API 文档：http://localhost:8000/docs

## 技术栈

### 后端

- Python 3.11+ / FastAPI 0.115 / SQLAlchemy 2.0
- PostgreSQL 16 / Redis 7.x / ChromaDB 0.5
- LangChain 0.2 / OpenAI API

### 前端

- Vue 3.4+ / TypeScript 5.4+ / Vite 5.4
- Pinia 2.1 / Element Plus 2.7 / TailwindCSS 3.4

## 项目结构

```
medical-agent/
├── backend/
│   ├── app/
│   │   ├── api/           # API 路由
│   │   ├── core/          # 核心配置
│   │   ├── models/         # 数据模型
│   │   ├── schemas/        # Pydantic 模型
│   │   ├── services/       # 业务逻辑
│   │   ├── agents/         # Agent 实现
│   │   └── rag/            # RAG 模块
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/            # API 调用
│   │   ├── components/     # Vue 组件
│   │   ├── views/          # 页面视图
│   │   ├── stores/         # Pinia 状态
│   │   └── router/         # 路由配置
│   └── package.json
├── docker-compose.yml
└── README.md
```

## API 端点

### 认证

- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `GET /api/auth/me` - 获取当前用户信息

### 对话

- `POST /api/chat/stream` - SSE 流式对话
- `GET /api/chat/history` - 获取对话历史
- `DELETE /api/chat/{id}` - 删除对话

### 健康档案

- `GET /api/health/profile` - 获取健康档案
- `PUT /api/health/profile` - 更新健康档案
- `GET /api/health/allergies` - 获取过敏史
- `POST /api/health/allergies` - 添加过敏记录

### 知识库

- `GET /api/knowledge/search` - 知识检索
- `GET /api/knowledge/categories` - 获取分类

## 安全说明

⚠️ **免责声明**：本平台所有回复仅供参考，不构成医疗诊断建议。如有健康问题，请及时就医。

## License

MIT License
