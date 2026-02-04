from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# API文档配置
tags_metadata = [
    {
        "name": "authentication",
        "description": "用户认证和授权相关接口，包括登录、注册、获取当前用户信息等",
    },
    {
        "name": "organizations",
        "description": "编制管理接口，支持编制的创建、查询、更新和删除操作",
    },
    {
        "name": "equipment",
        "description": "装备目录管理接口，管理装备类型、规格和分类",
    },
    {
        "name": "inventory",
        "description": "库存管理接口，包括单件装备和数量型装备的管理",
    },
    {
        "name": "transfers",
        "description": "装备流转接口，支持拉模式申请、推模式下发和召回机制",
    },
]

app = FastAPI(
    title="装备物流管理系统 API",
    description="""
## 系统简介

基于编制的分级装备物流管理系统，支持多层级编制结构和完整的装备流转流程。

## 主要功能

* **编制管理**: 支持多层级编制结构（大队-中队-小队）
* **装备目录**: 管理装备类型、规格和分类
* **库存管理**: 单件装备（序列号）和数量型装备管理
* **装备流转**: 
  - 拉模式（下级申请）
  - 推模式（上级主动下发）
  - 召回机制（紧急召回）

## 认证方式

使用JWT Bearer Token认证，在请求头中添加：
```
Authorization: Bearer <your_token>
```

## 权限角色

* **SYSTEM_ADMIN**: 系统管理员，拥有所有权限
* **ORG_LEADER**: 编制负责人，可管理本级及下级编制
* **MEMBER**: 普通成员，只能查看和申请
    """,
    version="1.0.0",
    openapi_tags=tags_metadata,
    docs_url="/docs",
    redoc_url="/redoc",
    contact={
        "name": "技术支持",
        "email": "support@example.com",
    },
    license_info={
        "name": "MIT License",
    },
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该设置具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "民用装备后勤管理系统 API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# 注册路由
from app.api.v1 import organizations, transfers, equipment, inventory, auth

app.include_router(
    auth.router,
    prefix="/api/v1/auth",
    tags=["authentication"]
)

app.include_router(
    organizations.router,
    prefix="/api/v1/organizations",
    tags=["organizations"]
)

app.include_router(
    equipment.router,
    prefix="/api/v1/equipment",
    tags=["equipment"]
)

app.include_router(
    inventory.router,
    prefix="/api/v1/inventory",
    tags=["inventory"]
)

app.include_router(
    transfers.router,
    prefix="/api/v1/transfers",
    tags=["transfers"]
)

# 启动事件
@app.on_event("startup")
async def startup_event():
    print("🚀 装备物流管理系统 API 启动成功")
    print(f"📚 API文档: http://localhost:8000/docs")
    print(f"📖 ReDoc文档: http://localhost:8000/redoc")

@app.on_event("shutdown")
async def shutdown_event():
    print("👋 装备物流管理系统 API 关闭")
