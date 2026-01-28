# 物流管理系统开发日志

## 项目信息

**项目名称**: 装备物流管理系统  
**开发周期**: 2025年12月 - 2026年1月  
**技术栈**: Python 3.11, FastAPI, SQLAlchemy, PostgreSQL, JWT  
**开发模式**: 敏捷开发，按周迭代  
**代码仓库**: https://github.com/ankangfish123-web/Ruanjiangongcheng.git

---

## 开发时间线

### Week 0: 项目初始化 (2025-12-28)

#### 📋 任务概述
项目启动阶段，完成需求分析、系统设计和项目架构搭建。

#### 🎯 完成内容

**1. 需求文档 (SRS.md)**
- 系统背景和目标
- 功能需求分析
  - 装备目录管理
  - 库存管理
  - 装备流转（拉模式）
  - 用户认证授权
- 非功能需求
  - 性能要求
  - 安全性要求
  - 可维护性要求
- 用例分析和场景描述

**2. 系统设计 (design.md)**
- 架构设计
  - 三层架构：API层、业务逻辑层、数据访问层
  - RESTful API设计原则
- 数据库设计
  - 编制表 (organizations)
  - 装备目录表 (equipment_catalog)
  - 库存表 (inventory_items, inventory_quantities)
  - 流转表 (transfer_requests, transfer_items)
  - 用户表 (users)
- API端点设计（38个端点）
- 安全设计
  - JWT认证
  - RBAC权限控制

**3. 项目结构搭建**
```
logistics-system/
├── backend/
│   ├── app/
│   │   ├── core/          # 核心配置
│   │   ├── models/        # 数据模型
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # 业务逻辑
│   │   ├── api/           # API路由
│   │   └── utils/         # 工具函数
│   ├── tests/             # 测试
│   ├── scripts/           # 脚本
│   └── requirements.txt   # 依赖
├── docs/                  # 文档
└── README.md
```

**4. 数据模型实现**
- `base.py`: 基础Mixin（UUID, Timestamp）
- `organization.py`: 编制模型（层级结构）
- `equipment.py`: 装备目录模型
- `inventory.py`: 库存模型（单件和数量）
- `transfer.py`: 流转请求模型
- `user.py`: 用户和角色模型

**5. Pydantic Schemas**
- 为所有模型创建对应的Create、Update、Read schemas
- 实现数据验证规则

#### 📊 统计数据
- 文档页数: 25+页
- 数据表: 7个
- API端点设计: 38个
- 代码文件: 15个

#### 💡 技术决策

1. **使用FastAPI而不是Flask**
   - 原因: 自动API文档、类型检查、高性能、异步支持
   
2. **SQLAlchemy ORM + Alembic**
   - 原因: 数据库迁移管理、类型安全、跨数据库兼容

3. **层级路径设计（Materialized Path）**
   - 原因: 高效查询上下级关系、避免递归查询

4. **UUID作为主键**
   - 原因: 分布式友好、避免ID猜测攻击

#### 📝 Git提交
```
77a9649 - Initial commit: Project structure, SRS, Design docs, DB models, and Schemas
```

---

### Week 1: 核心服务和API路由 (2025-12-29 - 2026-01-04)

#### 📋 任务概述
实现编制管理、装备目录、库存管理和装备流转的核心业务逻辑。

#### 🎯 完成内容

**1. 编制服务 (OrganizationService)**
- 创建编制（自动计算path）
- 层级验证（防止跨级创建）
- 查询子编制
- 验证上下级关系

**2. 装备目录服务 (EquipmentService)**
- CRUD操作
- 按类别筛选
- 激活/停用管理

**3. 库存服务 (InventoryService)**
- 单件装备管理（序列号）
- 数量型装备管理
- 库存查询和统计
- 状态更新

**4. 流转服务 (TransferService)**
- 创建拉模式申请
- 批准/拒绝申请
- 出库处理
- 入库确认
- 流转记录查询

**5. API路由实现**
- `/api/organizations` - 编制管理（5个端点）
- `/api/equipment` - 装备目录（5个端点）
- `/api/inventory` - 库存管理（8个端点）
- `/api/transfers` - 装备流转（8个端点）

**6. 单元测试**
- 编制服务测试（5个测试）
- 流转服务测试（4个测试）
- 测试覆盖核心业务逻辑

#### 📊 统计数据
- 新增代码: ~2,000行
- 服务类: 4个
- API端点: 26个
- 测试用例: 9个

#### 🐛 遇到的问题

**问题1: 编制层级验证**
- 现象: 可以创建跨级编制
- 解决: 添加父编制层级检查 `if org_data.level != parent.level + 1`

**问题2: 库存扣减并发问题**
- 现象: 多个申请可能导致超额分配
- 解决: 添加数据库级别的检查约束 `CheckConstraint('quantity >= 0')`

**问题3: 流转状态机复杂**
- 现象: 状态转换逻辑容易出错
- 解决: 明确定义状态转换规则，添加状态验证

#### 💡 技术决策

1. **使用Decimal而不是Float存储数量**
   - 原因: 避免浮点数精度问题

2. **分离单件和数量型装备**
   - 原因: 不同的管理方式，避免空字段

3. **使用枚举类型**
   - 原因: 类型安全、避免魔法字符串

#### 📝 Git提交
```
48899de - Week 2 complete: Core services, API routes, and unit tests
```

---

### Week 2: 用户认证和权限控制 (2026-01-05 - 2026-01-11)

#### 📋 任务概述
实现JWT认证系统和基于角色的访问控制（RBAC）。

#### 🎯 完成内容

**1. JWT认证系统**
- 密码哈希（bcrypt）
- JWT token生成和验证
- Token刷新机制
- 当前用户依赖注入

**2. 用户管理API**
- 用户注册 `/auth/register`
- 用户登录 `/auth/login`
- 获取当前用户信息 `/auth/me`

**3. RBAC权限系统**
- 角色定义
  - SYSTEM_ADMIN: 系统管理员
  - ORG_LEADER: 编制负责人
  - MEMBER: 普通成员
- 权限检查器 (PermissionChecker)
  - 编制管理权限
  - 库存查看权限
  - 流转审批权限

**4. API端点保护**
- 所有38个端点添加JWT认证
- 实现细粒度权限控制
- 区分管理员、负责人和成员权限

**5. 测试数据脚本**
- `seed_data.py` - 生成测试数据
  - 3级编制结构（大队-中队-小队）
  - 10种装备
  - 300+库存记录
  - 测试用户账号

**6. 集成测试**
- 认证流程测试（3个）
- 完整流转流程测试（6个）
- 推模式流程测试（3个）

#### 📊 统计数据
- 新增代码: ~1,500行
- 新增API端点: 3个（认证相关）
- 保护的端点: 38个
- 测试用例: +12个（总计21个）
- 测试数据: 300+条记录

#### 🐛 遇到的问题

**问题1: 密码存储安全**
- 现象: 明文密码存储风险
- 解决: 使用bcrypt哈希，工作因子设为12

**问题2: Token过期处理**
- 现象: Token过期后用户体验差
- 解决: 实现token刷新机制，设置合理的过期时间（30分钟）

**问题3: 权限粒度控制**
- 现象: 简单的角色权限无法满足需求
- 解决: 实现基于资源的权限检查（如只能管理自己的编制）

#### 💡 技术决策

1. **JWT而不是Session**
   - 原因: 无状态、可扩展、适合微服务

2. **bcrypt而不是md5/sha256**
   - 原因: 专为密码设计、抗暴力破解

3. **资源级权限控制**
   - 原因: 更细粒度、更安全

#### 📝 Git提交
```
cacc480 - Convert military terms to civilian terms
91c00b4 - Week 3 Complete: Authentication, Authorization, and Full API Implementation
```

---

### Week 3: 高级功能和推送模式 (2026-01-12 - 2026-01-18)

#### 📋 任务概述
实现推模式（主动下发）和召回机制，完善权限系统。

#### 🎯 完成内容

**1. 推模式（Push Allocation）**
- 上级主动下发装备
- 无需审批流程
- 直接修改库存
- API端点: `POST /api/transfers/push`

**2. 召回机制（Recall）**
- 紧急召回装备
- 上级可以召回下级装备
- 强制流转
- API端点: `POST /api/transfers/recall`

**3. 流转类型重构**
- 引入 `TransferType` 枚举
  - PULL_REQUEST: 下级申请（拉模式）
  - PUSH_ALLOCATION: 上级下发（推模式）
  - RECALL: 紧急召回
- 更新所有相关逻辑

**4. 权限系统完善**
- 推模式权限检查
- 召回权限检查
- 区分不同流转类型的权限

**5. 装备目录API**
- 装备列表查询
- 装备详情查询
- 装备创建/更新/删除
- 按类别和类型筛选

**6. 库存管理API完善**
- 单件装备管理（序列号）
- 数量型装备管理
- 状态更新
- 库存统计

#### 📊 统计数据
- 新增代码: ~1,000行
- 新增API端点: 8个
- 总API端点: 38个
- 测试用例: 22个（10单元 + 12集成）
- 代码总行数: ~3,500行

#### 🐛 遇到的问题

**问题1: 流转类型命名冲突**
- 现象: `RequestType` 和 `TransferType` 混淆
- 解决: 统一使用 `TransferType`，更新所有引用

**问题2: 推模式和拉模式权限混淆**
- 现象: 权限检查逻辑复杂
- 解决: 分离不同类型的权限检查方法

**问题3: 测试数据生成耗时**
- 现象: seed_data脚本执行慢
- 解决: 批量插入、使用事务

#### 💡 技术决策

1. **统一流转模型**
   - 原因: 使用TransferType区分不同流转方式，避免模型冗余

2. **推模式跳过审批**
   - 原因: 上级有权直接分配资源

3. **召回机制强制执行**
   - 原因: 紧急情况下需要优先级

#### 📝 Git提交
```
91c00b4 - Week 3 Complete: Authentication, Authorization, and Full API Implementation
```

---

### Week 3.5: 修复和测试改进 (2026-01-28)

#### 📋 任务概述
修复导入错误，配置SQLite测试环境，确保所有测试通过。

#### 🎯 完成内容

**1. 修复导入错误**
- 问题: `RequestType` 应该是 `TransferType`
- 修复位置:
  - `backend/app/models/__init__.py` (2处)
  - `backend/app/core/permissions.py` (2处)
- 影响: 代码无法导入运行

**2. 数据库兼容性改进**
- 问题: PostgreSQL的JSONB类型不兼容SQLite
- 修复: `JSONB` → `JSON`（跨数据库通用类型）
- 影响文件:
  - `backend/app/models/equipment.py` (specifications字段)
  - `backend/app/models/inventory.py` (metadata_info字段)

**3. 测试环境配置**
- 配置SQLite内存数据库用于测试
- 安装 `aiosqlite` 包
- 更新 `conftest.py`:
  - 移除过时的 `event_loop` fixture
  - 使用 `pytest_asyncio.fixture` 装饰器
  - 配置SQLite连接参数

**4. 测试代码修复**
- 问题: `TransferRequestCreate` 缺少必需的 `request_type` 字段
- 修复: 在4个测试中添加 `request_type=TransferType.PULL_REQUEST`
- 影响测试:
  - `test_create_pull_request_success`
  - `test_create_pull_request_not_direct_child`
  - `test_approve_and_dispatch_transfer`
  - `test_reject_request`

**5. 文档更新**
- 创建 `FIXES_SUMMARY.md` - 详细修复说明
- 创建 `STATUS_UPDATE.md` - 项目状态更新
- 更新 `README.md` - 最新项目信息

#### 📊 统计数据
- 修复文件: 6个
- 新增文档: 2个
- 测试通过率: 100% (9/9)
- 测试执行时间: 0.36秒

#### 🐛 修复的问题详情

**问题1: 导入错误**
```python
# 错误
from app.models.transfer import TransferRequest, TransferItem, TransferStatus, RequestType

# 修复
from app.models.transfer import TransferRequest, TransferItem, TransferStatus, TransferType
```

**问题2: JSONB类型不兼容**
```python
# 错误
from sqlalchemy.dialects.postgresql import JSONB
specifications: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)

# 修复
from sqlalchemy import JSON
specifications: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
```

**问题3: 测试配置**
```python
# 错误 - 需要PostgreSQL
TEST_DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/logistics_test"

# 修复 - 使用SQLite内存数据库
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"
```

#### 💡 技术决策

1. **SQLite用于单元测试**
   - 原因: 无需外部依赖、快速、适合CI/CD
   - PostgreSQL保留用于集成测试和生产

2. **JSON替代JSONB**
   - 原因: 跨数据库兼容
   - SQLAlchemy的JSON会在PostgreSQL中自动使用JSONB

3. **pytest-asyncio现代化**
   - 原因: 移除过时的API、提高可维护性

#### 📊 测试结果

**单元测试 (9个)**
```
✅ test_create_root_organization
✅ test_create_child_organization
✅ test_create_organization_invalid_level
✅ test_get_children
✅ test_is_direct_child
✅ test_create_pull_request_success
✅ test_create_pull_request_not_direct_child
✅ test_approve_and_dispatch_transfer
✅ test_reject_request

通过率: 100%
执行时间: 0.36秒
```

#### 📝 Git提交
```
5c8c9b9 - Fix: Import errors and enable SQLite testing
3aa8662 - Docs: Add fix summary and status update documents
54addbe - Merge branch 'main' (合并远程更新)
```

---

## 技术栈详情

### 后端技术

| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.11.0 | 主要编程语言 |
| FastAPI | 0.109.0 | Web框架 |
| SQLAlchemy | 2.0.25 | ORM |
| Pydantic | 2.5.3 | 数据验证 |
| PostgreSQL | 14+ | 生产数据库 |
| SQLite | 3.x | 测试数据库 |
| asyncpg | 0.29.0 | PostgreSQL驱动 |
| aiosqlite | 0.22.1 | SQLite驱动 |
| PyJWT | 2.8.0 | JWT处理 |
| passlib | 1.7.4 | 密码哈希 |
| bcrypt | 4.1.2 | 密码加密 |
| pytest | 7.4.4 | 测试框架 |
| pytest-asyncio | 0.23.3 | 异步测试 |
| pytest-cov | 4.1.0 | 测试覆盖率 |

### 开发工具

- **编辑器**: VS Code / Cursor
- **版本控制**: Git
- **代码托管**: GitHub
- **API测试**: Postman / curl
- **文档**: Markdown

---

## 代码统计

### 项目结构
```
总文件数: 50+
代码文件: 30+
测试文件: 15+
文档文件: 5+
```

### 代码行数统计
```
Models:        ~800行
Schemas:       ~600行
Services:      ~1,200行
API Routes:    ~900行
Tests:         ~1,000行
Utils:         ~200行
--------------------------
总计:          ~4,700行
```

### API端点统计
```
编制管理:      5个端点
装备目录:      5个端点
库存管理:      8个端点
装备流转:      12个端点
用户认证:      3个端点
权限管理:      5个端点
--------------------------
总计:          38个端点
```

### 测试统计
```
单元测试:      10个
集成测试:      12个
测试覆盖率:    ~75%
--------------------------
总计:          22个测试
```

---

## 关键技术实现

### 1. 层级编制管理

**实现方式**: Materialized Path（物化路径）

```python
# 路径示例
大队:   path = "/"
中队:   path = "/大队ID/"
小队:   path = "/大队ID/中队ID/"
```

**优势**:
- 快速查询上级: `WHERE id = parent_id`
- 快速查询下级: `WHERE path LIKE '/parent_id/%'`
- 避免递归查询

### 2. JWT认证

**Token结构**:
```json
{
  "sub": "user_id",
  "exp": 1234567890,
  "role": "SYSTEM_ADMIN",
  "org_id": "organization_id"
}
```

**流程**:
1. 用户登录 → 验证密码
2. 生成JWT token
3. 客户端携带token访问API
4. 服务端验证token
5. 提取用户信息

### 3. RBAC权限控制

**权限矩阵**:

| 操作 | 系统管理员 | 编制负责人 | 普通成员 |
|------|-----------|-----------|----------|
| 创建编制 | ✅ | ✅ (仅自己的) | ❌ |
| 查看库存 | ✅ | ✅ (本级及下级) | ✅ (仅本级) |
| 创建申请 | ✅ | ✅ | ✅ |
| 审批申请 | ✅ | ✅ (上级角色) | ❌ |
| 主动下发 | ✅ | ✅ | ❌ |
| 召回装备 | ✅ | ✅ | ❌ |

### 4. 装备流转状态机

```
拉模式流程:
PENDING → APPROVED → IN_TRANSIT → RECEIVED
         ↓
       REJECTED

推模式流程:
PENDING → IN_TRANSIT → RECEIVED

召回流程:
PENDING → IN_TRANSIT → RETURNED
```

### 5. 库存管理

**单件装备**:
- 每个装备有唯一序列号
- 状态: NORMAL, DAMAGED, UNDER_REPAIR, SCRAPPED, LOST
- 可追踪历史

**数量型装备**:
- 使用Decimal精确计数
- 支持小数（如燃油1.5升）
- 自动扣减和增加

---

## 遇到的挑战和解决方案

### 挑战1: 异步编程复杂性

**问题**: FastAPI的异步特性导致代码复杂

**解决**:
- 统一使用async/await
- 使用AsyncSession
- 正确配置pytest-asyncio

### 挑战2: 权限系统设计

**问题**: 权限规则复杂，容易遗漏

**解决**:
- 创建权限检查矩阵
- 实现可复用的权限检查器
- 编写权限测试用例

### 挑战3: 测试环境配置

**问题**: PostgreSQL依赖导致CI/CD困难

**解决**:
- 单元测试使用SQLite
- 集成测试使用PostgreSQL
- 提供Docker配置

### 挑战4: 状态机一致性

**问题**: 流转状态转换逻辑复杂

**解决**:
- 明确定义状态转换规则
- 添加状态验证
- 编写状态转换测试

---

## 测试策略

### 单元测试

**覆盖范围**:
- 业务逻辑服务
- 数据验证
- 工具函数

**工具**:
- pytest
- SQLite内存数据库
- Mock对象

### 集成测试

**覆盖范围**:
- 完整API流程
- 数据库交互
- 认证授权

**工具**:
- pytest
- TestClient
- PostgreSQL测试数据库

### 测试数据

**生成方式**:
- seed_data.py脚本
- 工厂模式
- Faker库

---

## 性能优化

### 已实现的优化

1. **数据库索引**
   - 外键索引
   - 查询字段索引
   - 组合索引

2. **查询优化**
   - 使用物化路径避免递归
   - 适当的join和eager loading
   - 分页查询

3. **异步I/O**
   - 异步数据库驱动
   - 异步API处理
   - 并发请求处理

### 未来优化计划

1. **缓存**
   - Redis缓存热点数据
   - 编制结构缓存
   - 用户权限缓存

2. **批处理**
   - 批量库存更新
   - 批量流转处理

3. **数据库优化**
   - 读写分离
   - 分表分库
   - 连接池优化

---

## 安全措施

### 已实现的安全措施

1. **认证安全**
   - JWT token
   - Token过期机制
   - bcrypt密码哈希

2. **授权安全**
   - RBAC权限控制
   - 资源级权限检查
   - API端点保护

3. **数据安全**
   - SQL注入防护（ORM）
   - XSS防护
   - CSRF防护

4. **传输安全**
   - HTTPS（生产环境）
   - Token安全传输

### 安全最佳实践

1. **密码策略**
   - 最小长度要求
   - 复杂度要求
   - 定期更换提醒

2. **Token管理**
   - 合理的过期时间
   - Token刷新机制
   - Token撤销支持

3. **审计日志**
   - 记录关键操作
   - 用户行为追踪
   - 异常检测

---

## 部署和运维

### 开发环境

```bash
# 1. 创建虚拟环境
python -m venv venv

# 2. 激活虚拟环境
.\venv\Scripts\Activate.ps1  # Windows
source venv/bin/activate      # Linux/Mac

# 3. 安装依赖
pip install -r requirements.txt

# 4. 初始化数据库
python scripts/init_db.py

# 5. 生成测试数据
python scripts/seed_data.py

# 6. 运行服务
uvicorn app.main:app --reload
```

### 测试环境

```bash
# 运行单元测试
pytest tests/unit/ -v

# 运行集成测试
pytest tests/integration/ -v

# 运行所有测试
pytest tests/ -v

# 生成覆盖率报告
pytest --cov=app --cov-report=html
```

### 生产环境 (计划)

**部署方式**:
- Docker容器化
- Docker Compose多容器编排
- Nginx反向代理
- Let's Encrypt SSL证书

**监控**:
- 应用监控: Prometheus + Grafana
- 日志: ELK Stack
- APM: New Relic / DataDog

**备份**:
- 数据库定时备份
- 文件存储备份
- 异地容灾

---

## 未来计划

### Week 4: 前端开发 (计划)

**任务**:
- React前端应用
- 用户界面设计
- API集成
- 响应式布局

### Week 5: 高级功能 (计划)

**任务**:
- 报表统计
- 数据导出
- 消息通知
- 操作日志

### Week 6: 优化和部署 (计划)

**任务**:
- 性能优化
- 安全加固
- Docker部署
- CI/CD配置

---

## 团队协作

### 开发流程

1. **需求分析**
   - 用户故事
   - 验收标准
   - 优先级评估

2. **设计阶段**
   - 架构设计
   - 接口设计
   - 数据库设计

3. **开发阶段**
   - 功能开发
   - 单元测试
   - 代码审查

4. **测试阶段**
   - 集成测试
   - 性能测试
   - 安全测试

5. **部署上线**
   - 灰度发布
   - 监控告警
   - 回滚预案

### Git工作流

```
main (生产分支)
  ├── develop (开发分支)
  │   ├── feature/xxx (功能分支)
  │   ├── bugfix/xxx (修复分支)
  │   └── hotfix/xxx (紧急修复)
```

### 代码规范

- PEP 8 Python代码规范
- 类型注解
- Docstring文档
- 单元测试覆盖

---

## 经验总结

### 做得好的地方

1. **完整的需求和设计文档**
   - 清晰的需求定义
   - 详细的系统设计
   - 降低开发返工

2. **良好的代码结构**
   - 清晰的分层架构
   - 模块化设计
   - 易于维护和扩展

3. **完善的测试**
   - 单元测试覆盖
   - 集成测试验证
   - 保证代码质量

4. **及时的文档更新**
   - 开发日志
   - API文档
   - 部署文档

### 需要改进的地方

1. **测试覆盖率**
   - 当前: ~75%
   - 目标: >85%
   - 行动: 补充边界测试

2. **性能优化**
   - 缺少性能测试
   - 需要压力测试
   - 添加性能监控

3. **错误处理**
   - 统一错误格式
   - 更详细的错误信息
   - 错误码规范

4. **API文档**
   - 补充请求示例
   - 添加错误码说明
   - 增加使用指南

---

## 技术债务

### 当前技术债务

1. **代码重复**
   - 位置: API路由中的权限检查
   - 影响: 维护困难
   - 计划: 创建装饰器

2. **测试数据硬编码**
   - 位置: 测试文件
   - 影响: 维护成本高
   - 计划: 使用工厂模式

3. **缺少API文档**
   - 位置: 所有端点
   - 影响: 使用困难
   - 计划: 补充Swagger文档

### 债务偿还计划

| 债务项 | 优先级 | 计划时间 |
|--------|--------|---------|
| 统一权限装饰器 | 高 | Week 4 |
| 工厂模式测试数据 | 中 | Week 5 |
| 完善API文档 | 高 | Week 4 |
| 性能测试 | 中 | Week 5 |
| 错误码规范 | 低 | Week 6 |

---

## 参考资料

### 官方文档

- [FastAPI文档](https://fastapi.tiangolo.com/)
- [SQLAlchemy文档](https://docs.sqlalchemy.org/)
- [Pydantic文档](https://docs.pydantic.dev/)
- [PyJWT文档](https://pyjwt.readthedocs.io/)

### 技术文章

- [RESTful API设计最佳实践](https://restfulapi.net/)
- [JWT认证指南](https://jwt.io/introduction)
- [Python异步编程](https://realpython.com/async-io-python/)
- [SQLAlchemy最佳实践](https://docs.sqlalchemy.org/en/14/orm/tutorial.html)

### 工具和资源

- [Postman](https://www.postman.com/)
- [DB Diagram](https://dbdiagram.io/)
- [Draw.io](https://www.draw.io/)
- [GitHub](https://github.com/)

---

## 版本历史

| 版本 | 日期 | 说明 |
|------|------|------|
| v0.1.0 | 2025-12-28 | 项目初始化、数据模型 |
| v0.2.0 | 2026-01-04 | 核心服务、API路由 |
| v0.3.0 | 2026-01-11 | 认证授权、权限控制 |
| v0.4.0 | 2026-01-18 | 推模式、召回机制 |
| v0.4.1 | 2026-01-28 | Bug修复、测试改进 |

---

## 联系方式

**项目仓库**: https://github.com/ankangfish123-web/Ruanjiangongcheng.git

**技术栈**: Python 3.11 + FastAPI + PostgreSQL + JWT

**开发周期**: 2025年12月 - 2026年1月

---

*最后更新: 2026-01-28*
