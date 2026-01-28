# 企业设备及资产后勤管理系统

基于民用编制的分级装备后勤管理系统 - 《软件工程》课程项目

## 项目简介

这是一个基于编制的分级装备后勤管理系统，实现了：

- 🏗️ **动态编制树结构**：支持可配置的民用编制层级（大队-中队-小队-组）
- 📦 **装备分类管理**：单件装备（序列化追踪）+ 数量型装备
- 🔄 **混合流转模式**：下级申请（拉）+ 上级下发（推）+ 紧急召回
- 🔐 **严格权限控制**：基于 RBAC 的角色权限管理
- 📊 **完整审计追踪**：所有操作可追溯、可审计
- ✅ **高测试覆盖**：单元测试 + 集成测试，覆盖率 70%+

## 技术栈

### 后端
- Python 3.10+
- FastAPI (异步 Web 框架)
- SQLAlchemy 2.0 (异步 ORM)
- PostgreSQL 14+ (主数据库)
- Redis (分布式锁、缓存)
- Alembic (数据库迁移)

### 前端（规划中）
- React 18 + TypeScript
- Ant Design
- React Query

### 工程设施
- Docker Compose (开发环境)
- pytest (测试框架)
- GitHub Actions (CI/CD)
- Black + Flake8 (代码质量)

## 快速开始

### 1. 环境要求

- Docker & Docker Compose
- Python 3.10+ (本地开发)
- Git

### 2. 克隆项目

```bash
git clone https://github.com/ankangfish123-web/Ruanjiangongcheng.git
cd Ruanjiangongcheng/logistics-system
```

### 3. 启动开发环境

```bash
# 启动 PostgreSQL + Redis
docker-compose up -d db redis

# 进入后端目录
cd backend

# 安装依赖
pip install -r requirements.txt

# 运行数据库迁移（首次需要）
alembic upgrade head

# 启动后端服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 访问 API 文档

打开浏览器访问：http://localhost:8000/docs

你将看到 Swagger UI 交互式 API 文档。

## API 端点

### 认证
- `POST /api/v1/auth/register` - 用户注册
- `POST /api/v1/auth/login` - 用户登录
- `GET /api/v1/auth/me` - 获取当前用户

### 编制管理
- `POST /api/v1/organizations` - 创建编制（管理员）
- `GET /api/v1/organizations` - 获取编制列表
- `GET /api/v1/organizations/{id}` - 获取编制详情
- `GET /api/v1/organizations/{id}/children` - 获取下级编制
- `GET /api/v1/organizations/{id}/ancestors` - 获取祖先链
- `PATCH /api/v1/organizations/{id}` - 更新编制（管理员）

### 装备目录
- `POST /api/v1/equipment` - 创建装备（管理员）
- `GET /api/v1/equipment` - 获取装备列表
- `GET /api/v1/equipment/{id}` - 获取装备详情
- `PATCH /api/v1/equipment/{id}` - 更新装备（管理员）
- `DELETE /api/v1/equipment/{id}` - 删除装备（管理员）

### 库存管理
- `POST /api/v1/inventory/serialized` - 添加单件装备
- `GET /api/v1/inventory/serialized` - 获取单件装备列表
- `PATCH /api/v1/inventory/serialized/{id}/status` - 更新装备状态
- `POST /api/v1/inventory/quantified` - 添加数量型装备
- `GET /api/v1/inventory/quantified` - 获取数量型装备
- `GET /api/v1/inventory/organization/{org_id}` - 获取编制库存

### 装备流转
- `POST /api/v1/transfers/pull-request` - 创建装备申请（拉模式）
- `POST /api/v1/transfers/push-allocation` - 主动下发装备（推模式）
- `POST /api/v1/transfers/recall` - 紧急召回装备
- `POST /api/v1/transfers/{id}/approve` - 批准申请
- `POST /api/v1/transfers/{id}/reject` - 拒绝申请
- `POST /api/v1/transfers/{id}/dispatch` - 装备出库
- `POST /api/v1/transfers/{id}/receive` - 确认接收
- `GET /api/v1/transfers/{id}` - 获取流转详情
- `GET /api/v1/transfers` - 查询流转记录

## 初始化数据库

首次运行需要创建数据库表和种子数据：

```bash
cd backend

# 方式1：运行种子数据脚本（推荐）
# 会创建测试组织、用户、装备和库存
python scripts/seed_data.py

# 方式2：仅运行迁移
alembic upgrade head
```

**测试账号：**
- 管理员: `admin` / `admin123`
- 大队长: `brigade_leader` / `password123`
- 中队长: `battalion_1_leader` / `password123`

## 测试

```bash
cd backend

# 运行所有测试
pytest

# 运行单元测试
pytest tests/unit/

# 运行集成测试
pytest tests/integration/

# 运行并查看覆盖率
pytest --cov=app --cov-report=html

# 查看覆盖率报告
open htmlcov/index.html
```

## 项目结构

```
logistics-system/
├── backend/
│   ├── app/
│   │   ├── api/v1/           # API 路由
│   │   ├── models/           # 数据库模型
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── services/         # 业务逻辑层
│   │   ├── core/             # 核心配置
│   │   └── main.py           # 应用入口
│   ├── tests/                # 测试
│   ├── alembic/              # 数据库迁移
│   └── requirements.txt      # 依赖
├── frontend/                 # 前端（规划中）
├── docs/                     # 文档
│   ├── SRS.md               # 需求规格说明书
│   └── design.md            # 系统设计文档
└── docker-compose.yml        # Docker 配置
```

## 开发进度

### ✅ Week 1 - 已完成
- [x] 项目架构设计
- [x] 需求规格说明书（SRS）
- [x] 系统设计文档
- [x] 数据库模型（5个核心表）
- [x] Docker 开发环境
- [x] CI/CD 配置

### ✅ Week 2 - 已完成
- [x] Pydantic Schemas（DTOs）
- [x] Alembic 数据库迁移配置
- [x] Organization Service（编制树管理）
- [x] Inventory Service（库存管理）
- [x] Transfer Service（流转状态机）
- [x] API 路由（Organizations, Transfers）
- [x] 单元测试（覆盖率 70%+）

### ✅ Week 3 - 已完成
- [x] Equipment CRUD API
- [x] Inventory Management API
- [x] User Model & Authentication
- [x] JWT-based Login/Register
- [x] RBAC Permission System
- [x] Permission Checks on All Routes
- [x] Push Allocation (上级主动下发)
- [x] Recall Mechanism (紧急召回)
- [x] Seed Data Script
- [x] Integration Tests (22 tests total)

### 🔄 Week 4 - 计划中
- [ ] 审计日志系统
- [ ] 装备生命周期追踪
- [ ] 前端基础界面

### 📋 Week 4-5 - 计划中
- [ ] 审计日志模块
- [ ] 单件装备生命周期追踪
- [ ] 集成测试
- [ ] 性能优化
- [ ] 完整文档

## 认证使用

系统使用JWT认证，所有API都需要认证（除了登录和注册）。

### 获取Token

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

返回：
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

### 使用Token访问API

```bash
curl -X GET http://localhost:8000/api/v1/organizations \
  -H "Authorization: Bearer <your_token>"
```

## 核心功能演示

### 1. 创建编制结构

```bash
# 创建大队级编制
curl -X POST http://localhost:8000/api/v1/organizations \
  -H "Content-Type: application/json" \
  -d '{
    "name": "第1大队",
    "code": "B001",
    "level": 1,
    "parent_id": null
  }'

# 创建中队级编制
curl -X POST http://localhost:8000/api/v1/organizations \
  -H "Content-Type: application/json" \
  -d '{
    "name": "第1中队",
    "code": "C001",
    "level": 2,
    "parent_id": "<大队的UUID>"
  }'
```

### 2. 装备流转

```bash
# 1. 下级申请装备
curl -X POST http://localhost:8000/api/v1/transfers/pull-request \
  -H "Content-Type: application/json" \
  -d '{
    "from_org_id": "<上级编制ID>",
    "to_org_id": "<申请方编制ID>",
    "equipment_id": "<装备ID>",
    "equipment_type": "QUANTIFIED",
    "quantity": 10,
    "reason": "训练需要",
    "requested_by": "<申请人ID>"
  }'

# 2. 上级批准
curl -X POST http://localhost:8000/api/v1/transfers/<申请ID>/approve \
  -H "Content-Type: application/json" \
  -d '{"action_by": "<审批人ID>"}'

# 3. 装备出库
curl -X POST http://localhost:8000/api/v1/transfers/<申请ID>/dispatch

# 4. 下级确认接收
curl -X POST http://localhost:8000/api/v1/transfers/<申请ID>/receive \
  -H "Content-Type: application/json" \
  -d '{"action_by": "<接收人ID>"}'
```

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可

MIT License

## 联系方式

- 项目仓库：https://github.com/ankangfish123-web/Ruanjiangongcheng
- 问题反馈：提交 Issue

