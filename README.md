# 基于军用编制的分级装备后勤管理系统

## 项目简介

本系统是一个基于编制的分级库存与再分配系统，用于管理军用装备的库存、流转和审计。系统支持动态编制树结构、混合流转模式（推拉结合）、单件装备全生命周期追踪以及数量型装备库存管理。

## 核心特性

- **动态编制树管理**: 支持运行时配置的树形组织结构（营-连-排-班）
- **混合流转模式**: 
  - 拉模式：下级申请，上级批准下发
  - 推模式：上级主动下发
  - 紧急召回：上级召回下级装备
- **双类型装备管理**:
  - 单件装备（枪支、车辆）：序列号追踪，全生命周期管理
  - 数量型装备（弹药、油料）：库存数量管理
- **完整审计追踪**: 所有装备流转均可追溯
- **严格权限控制**: 基于角色的访问控制（RBAC）
- **高测试覆盖**: 单元测试+集成测试，覆盖率80%+

## 技术栈

### 后端
- Python 3.10+
- FastAPI (异步Web框架)
- SQLAlchemy 2.0 (ORM)
- PostgreSQL 14+ (数据库)
- Redis (分布式锁、缓存)
- Alembic (数据库迁移)

### 前端
- React 18 + TypeScript
- Ant Design (UI组件库)
- React Query (状态管理)
- Vite (构建工具)

### 工程设施
- Docker + Docker Compose
- pytest (测试框架)
- GitHub Actions (CI/CD)
- pre-commit (代码质量检查)

## 快速开始

### 前置要求

- Docker & Docker Compose
- Python 3.10+
- Node.js 18+
- Git

### 开发环境搭建

1. 克隆仓库
```bash
git clone <repository-url>
cd ankangfishHQ
```

2. 启动开发环境
```bash
docker-compose up -d
```

3. 初始化数据库
```bash
cd backend
alembic upgrade head
python scripts/init_data.py
```

4. 启动后端开发服务器
```bash
cd backend
uvicorn app.main:app --reload
```

5. 启动前端开发服务器
```bash
cd frontend
npm install
npm run dev
```

6. 访问应用
- 前端: http://localhost:5173
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

## 项目结构

```
logistics-system/
├── backend/           # 后端代码
│   ├── app/          # 应用代码
│   ├── tests/        # 测试代码
│   └── alembic/      # 数据库迁移
├── frontend/         # 前端代码
│   ├── src/          # 源代码
│   └── tests/        # 测试代码
├── docs/             # 文档
├── docker-compose.yml
└── README.md
```

## 测试

### 后端测试
```bash
cd backend
pytest --cov=app --cov-report=html
```

### 前端测试
```bash
cd frontend
npm run test:coverage
```

## 文档

详细文档请查看 `docs/` 目录:
- [需求规格说明书 (SRS)](docs/SRS.md)
- [系统设计文档](docs/design.md)
- [API文档](docs/API.md)
- [部署指南](docs/deployment.md)
- [用户手册](docs/user-manual.md)

## 开发团队

- 项目周期: 5周
- 团队规模: 4人
- 课程: 软件工程

## 许可证

本项目为课程作业项目。
