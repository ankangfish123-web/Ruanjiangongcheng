from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="民用装备后勤管理系统",
    description="基于编制的分级装备后勤管理系统 API",
    version="1.0.0"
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
    transfers.router,
    prefix="/api/v1/transfers",
    tags=["transfers"]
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
