# 项目启动指南

## 📦 启动脚本说明

项目提供了多种启动脚本，适配不同的使用场景。

---

## 🚀 快速启动

### 方式1: 一键启动（推荐）

**PowerShell**:
```powershell
.\start-all.ps1
```

**命令提示符**:
```cmd
start-all.bat
```

这会打开两个新窗口，分别运行前后端服务。

---

## 📝 脚本文件说明

### PowerShell 脚本 (.ps1)

| 脚本 | 用途 | 说明 |
|------|------|------|
| `start-backend.ps1` | 启动后端 | 自动激活虚拟环境，检查并安装依赖 |
| `start-frontend.ps1` | 启动前端 | 检查Node.js，自动安装npm依赖 |
| `start-all.ps1` | 同时启动 | 打开两个新窗口分别运行前后端 |

### 批处理脚本 (.bat)

| 脚本 | 用途 | 说明 |
|------|------|------|
| `start-backend.bat` | 启动后端 | 自动激活虚拟环境，检查并安装依赖 |
| `start-frontend.bat` | 启动前端 | 检查Node.js，自动安装npm依赖 |
| `start-all.bat` | 同时启动 | 打开两个新窗口分别运行前后端 |

---

## 🔧 分别启动

### 启动后端

**PowerShell**:
```powershell
.\start-backend.ps1
```

**命令提示符**:
```cmd
start-backend.bat
```

后端将在: http://localhost:8000 启动
- API文档: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 启动前端

**PowerShell**:
```powershell
.\start-frontend.ps1
```

**命令提示符**:
```cmd
start-frontend.bat
```

前端将在: http://localhost:3000 启动

---

## ⚠️ PowerShell 执行策略

如果运行 `.ps1` 脚本时提示权限错误，需要修改执行策略：

**临时允许（当前会话）**:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

**永久允许（推荐）**:
```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

或者直接使用 `.bat` 脚本，无需配置权限。

---

## 📋 首次启动清单

### 后端准备
- [x] Python 3.11+ 已安装
- [ ] 创建虚拟环境（脚本自动检查）
  ```bash
  cd backend
  py -m venv venv
  ```
- [ ] 安装依赖（脚本自动安装）
- [ ] PostgreSQL数据库（可选，测试用SQLite）

### 前端准备
- [x] Node.js 16+ 已安装
- [ ] 安装依赖（脚本自动安装）

---

## 🎯 启动流程

### 自动启动流程（脚本执行）

**后端启动**:
1. ✅ 检查虚拟环境是否存在
2. ✅ 激活虚拟环境
3. ✅ 检查依赖是否安装
4. ✅ 如需要，自动安装依赖
5. ✅ 启动 uvicorn 服务器

**前端启动**:
1. ✅ 检查 Node.js 是否安装
2. ✅ 检查 node_modules 是否存在
3. ✅ 如需要，自动执行 npm install
4. ✅ 启动 Vite 开发服务器

---

## 🌐 访问地址

### 开发环境

| 服务 | 地址 | 说明 |
|------|------|------|
| 前端应用 | http://localhost:3000 | React应用 |
| 后端API | http://localhost:8000 | FastAPI服务 |
| API文档 | http://localhost:8000/docs | Swagger UI |
| API文档 | http://localhost:8000/redoc | ReDoc |

---

## 🔑 测试账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 系统管理员 | admin | admin123 |
| 大队长 | brigade_leader | password123 |
| 中队长 | battalion_1_leader | password123 |

---

## 🛑 停止服务

在服务运行的终端窗口中按 `Ctrl + C`

---

## 🐛 常见问题

### 1. PowerShell脚本无法执行

**问题**: 提示 "无法加载文件，因为在此系统上禁止运行脚本"

**解决**:
```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

或使用 `.bat` 脚本。

### 2. 虚拟环境不存在

**问题**: "错误: 虚拟环境不存在！"

**解决**:
```bash
cd backend
py -m venv venv
```

### 3. Node.js未安装

**问题**: "错误: 未安装 Node.js！"

**解决**: 从 https://nodejs.org/ 下载并安装 Node.js LTS版本

### 4. 端口被占用

**问题**: "Address already in use"

**解决**:
```powershell
# 查找占用8000端口的进程
netstat -ano | findstr :8000
# 结束进程（PID是上一步查到的进程ID）
taskkill /PID <PID> /F
```

### 5. 依赖安装失败

**问题**: npm install 或 pip install 失败

**解决**:
```bash
# Python依赖
cd backend
.\venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt

# Node.js依赖
cd frontend
npm cache clean --force
npm install
```

### 6. 数据库连接失败

**问题**: "数据库连接错误"

**解决**: 
- 测试环境使用SQLite（自动）
- 生产环境需要配置PostgreSQL

---

## 📊 性能优化

### 后端优化
- 使用 `--workers` 参数启动多进程:
  ```bash
  uvicorn app.main:app --workers 4 --host 0.0.0.0 --port 8000
  ```

### 前端优化
- 生产构建:
  ```bash
  cd frontend
  npm run build
  ```

---

## 🔄 更新依赖

### 后端依赖更新
```bash
cd backend
.\venv\Scripts\Activate.ps1
pip install --upgrade -r requirements.txt
```

### 前端依赖更新
```bash
cd frontend
npm update
```

---

## 📖 详细文档

- [Week 4 开发计划](WEEK4_PLAN.md)
- [开发日志](DEVELOPMENT_LOG.md)
- [修复总结](FIXES_SUMMARY.md)
- [前端README](frontend/README.md)

---

## 💡 使用建议

1. **日常开发**: 使用 `start-all.ps1` 或 `start-all.bat` 一键启动
2. **调试后端**: 单独使用 `start-backend.ps1`
3. **调试前端**: 单独使用 `start-frontend.ps1`
4. **生产部署**: 参考 Docker 配置或部署文档

---

## 🎉 准备就绪！

现在你可以直接运行启动脚本，系统会自动处理所有配置和依赖安装。

**立即开始**:
```powershell
.\start-all.ps1
```

然后访问 http://localhost:3000 开始使用系统！
