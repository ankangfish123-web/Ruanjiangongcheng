# Week 4 开发计划 - 前端应用

## 概述

**目标**: 开发React前端应用，实现用户界面和后端API集成  
**时间**: Week 4  
**优先级**: 高

---

## 技术选型

### 前端框架
- **React 18.2** - 主框架
- **TypeScript** - 类型安全
- **Vite** - 构建工具（快速、现代）
- **React Router v6** - 路由管理

### UI组件库
**选项1: Ant Design (推荐)**
- 企业级组件库
- 完整的组件生态
- 适合管理后台
- 中文文档友好

**选项2: Material-UI**
- Google Material Design
- 组件丰富
- 自定义灵活

**选项3: Tailwind CSS + Headless UI**
- 高度自定义
- 现代化设计
- 学习曲线较陡

**建议**: 使用 **Ant Design**，适合快速开发企业管理系统

### 状态管理
- **Zustand** 或 **Redux Toolkit** - 全局状态
- **React Query** - 服务端状态、API请求缓存

### HTTP客户端
- **Axios** - HTTP请求
- 配置拦截器（token、错误处理）

### 其他工具
- **dayjs** - 日期处理
- **ahooks** - React Hooks工具库
- **lodash** - 工具函数

---

## 项目结构

```
logistics-system/
├── backend/              # 现有后端
└── frontend/             # 新建前端
    ├── public/           # 静态资源
    ├── src/
    │   ├── api/          # API请求封装
    │   ├── assets/       # 图片、样式等
    │   ├── components/   # 通用组件
    │   │   ├── Layout/   # 布局组件
    │   │   ├── Auth/     # 认证组件
    │   │   └── Common/   # 通用组件
    │   ├── pages/        # 页面组件
    │   │   ├── Login/    # 登录页
    │   │   ├── Dashboard/# 首页
    │   │   ├── Organization/ # 编制管理
    │   │   ├── Equipment/    # 装备目录
    │   │   ├── Inventory/    # 库存管理
    │   │   └── Transfer/     # 装备流转
    │   ├── hooks/        # 自定义Hooks
    │   ├── store/        # 状态管理
    │   ├── types/        # TypeScript类型
    │   ├── utils/        # 工具函数
    │   ├── App.tsx       # 根组件
    │   └── main.tsx      # 入口文件
    ├── package.json
    ├── tsconfig.json
    ├── vite.config.ts
    └── README.md
```

---

## 功能模块

### 1. 认证模块 (优先级: 最高)

#### 登录页面
- [x] 用户名/密码输入
- [x] 记住我功能
- [x] 登录验证
- [x] 错误提示
- [x] 跳转到首页

#### 认证管理
- [x] Token存储（localStorage）
- [x] Token自动刷新
- [x] 登出功能
- [x] 路由守卫（未登录跳转）

**API接口**:
- `POST /api/auth/login` - 登录
- `POST /api/auth/register` - 注册
- `GET /api/auth/me` - 获取当前用户

**预计时间**: 1天

---

### 2. 布局框架 (优先级: 高)

#### 主布局
- [x] 顶部导航栏
  - Logo
  - 用户信息
  - 登出按钮
- [x] 侧边菜单
  - 编制管理
  - 装备目录
  - 库存管理
  - 装备流转
  - 系统设置
- [x] 内容区域
- [x] 面包屑导航
- [x] 页脚

#### 响应式设计
- [x] 桌面端（>=1200px）
- [x] 平板端（768px-1199px）
- [x] 移动端（<768px）

**预计时间**: 1天

---

### 3. 编制管理模块 (优先级: 高)

#### 编制列表页
- [x] 树形展示编制结构
- [x] 搜索功能
- [x] 新增编制按钮
- [x] 编辑/删除操作
- [x] 权限控制（管理员/负责人）

#### 编制详情/编辑
- [x] 编制基本信息
  - 编制名称
  - 编制代码
  - 编制层级
  - 上级编制
  - 状态
- [x] 表单验证
- [x] 提交/取消

**API接口**:
- `GET /api/organizations` - 获取编制列表
- `GET /api/organizations/{id}` - 获取编制详情
- `POST /api/organizations` - 创建编制
- `PUT /api/organizations/{id}` - 更新编制
- `GET /api/organizations/{id}/children` - 获取子编制

**预计时间**: 1.5天

---

### 4. 装备目录模块 (优先级: 中)

#### 装备目录列表
- [x] 表格展示
  - 装备名称
  - 类别
  - 类型（单件/数量）
  - 单位
  - 最低持有层级
  - 状态
- [x] 筛选功能
  - 按类别筛选
  - 按类型筛选
  - 按状态筛选
- [x] 搜索功能
- [x] 分页
- [x] 新增装备
- [x] 编辑/删除操作

#### 装备详情/编辑
- [x] 装备基本信息表单
- [x] 规格参数（JSON编辑器）
- [x] 表单验证

**API接口**:
- `GET /api/equipment` - 获取装备列表
- `GET /api/equipment/{id}` - 获取装备详情
- `POST /api/equipment` - 创建装备
- `PUT /api/equipment/{id}` - 更新装备
- `DELETE /api/equipment/{id}` - 删除装备

**预计时间**: 1.5天

---

### 5. 库存管理模块 (优先级: 高)

#### 库存概览
- [x] 按编制展示库存统计
- [x] 库存数量汇总
- [x] 库存状态分布图
- [x] 库存预警（低于阈值）

#### 单件装备管理
- [x] 装备列表
  - 序列号
  - 装备名称
  - 所属编制
  - 状态
  - 入库时间
- [x] 状态更新
- [x] 装备详情

#### 数量型装备管理
- [x] 数量统计表
- [x] 数量调整
- [x] 入库/出库记录

**API接口**:
- `GET /api/inventory/items` - 获取单件装备
- `GET /api/inventory/quantities` - 获取数量统计
- `POST /api/inventory/items` - 添加单件装备
- `POST /api/inventory/quantities` - 添加数量
- `PUT /api/inventory/items/{id}` - 更新装备状态

**预计时间**: 2天

---

### 6. 装备流转模块 (优先级: 高)

#### 流转申请列表
- [x] 申请列表
  - 申请类型（拉/推/召回）
  - 流转方向
  - 装备信息
  - 数量
  - 状态
  - 申请时间
- [x] 筛选
  - 按状态筛选
  - 按类型筛选
  - 按时间筛选
- [x] 搜索

#### 创建申请（拉模式）
- [x] 选择上级编制
- [x] 选择装备
- [x] 输入数量
- [x] 填写理由
- [x] 提交申请

#### 主动下发（推模式）
- [x] 选择下级编制
- [x] 选择装备
- [x] 输入数量
- [x] 填写备注
- [x] 确认下发

#### 召回装备
- [x] 选择下级编制
- [x] 选择装备
- [x] 输入数量
- [x] 填写原因
- [x] 确认召回

#### 审批流程
- [x] 申请详情查看
- [x] 批准/拒绝操作
- [x] 填写审批意见
- [x] 审批历史

#### 出库/入库
- [x] 出库确认
- [x] 入库确认
- [x] 状态更新

**API接口**:
- `GET /api/transfers` - 获取流转列表
- `GET /api/transfers/{id}` - 获取流转详情
- `POST /api/transfers/pull` - 创建拉模式申请
- `POST /api/transfers/push` - 主动下发
- `POST /api/transfers/recall` - 召回装备
- `POST /api/transfers/{id}/approve` - 批准
- `POST /api/transfers/{id}/reject` - 拒绝
- `POST /api/transfers/{id}/dispatch` - 出库
- `POST /api/transfers/{id}/receive` - 入库

**预计时间**: 2.5天

---

### 7. 首页仪表板 (优先级: 中)

#### 数据概览
- [x] 总编制数
- [x] 装备种类数
- [x] 库存总数
- [x] 待处理申请数

#### 图表展示
- [x] 装备分布饼图
- [x] 流转趋势折线图
- [x] 库存状态柱状图
- [x] 近期活动时间线

#### 快捷操作
- [x] 快速创建申请
- [x] 待办事项
- [x] 最近流转记录

**预计时间**: 1.5天

---

## 开发计划

### Day 1: 项目初始化和认证
- [x] 初始化Vite + React + TypeScript项目
- [x] 配置路由
- [x] 配置Axios和API封装
- [x] 实现登录页面
- [x] 实现认证管理

### Day 2: 布局和编制管理
- [x] 实现主布局框架
- [x] 实现侧边菜单
- [x] 实现编制列表页
- [x] 实现编制表单

### Day 3: 装备目录和库存
- [x] 实现装备目录列表
- [x] 实现装备表单
- [x] 开始库存管理界面

### Day 4-5: 库存管理完善
- [x] 完善库存管理功能
- [x] 实现库存统计
- [x] 实现状态管理

### Day 6-7: 装备流转
- [x] 实现流转列表
- [x] 实现拉模式申请
- [x] 实现推模式下发
- [x] 实现召回功能

### Day 8: 审批和流程
- [x] 实现审批界面
- [x] 实现出库/入库
- [x] 完善流转流程

### Day 9: 首页和优化
- [x] 实现首页仪表板
- [x] 数据可视化
- [x] 性能优化

### Day 10: 测试和修复
- [x] 端到端测试
- [x] Bug修复
- [x] 文档完善

---

## 技术要求

### 代码质量
- [x] TypeScript类型完整
- [x] ESLint代码规范
- [x] 组件注释和文档
- [x] 代码复用和模块化

### 性能优化
- [x] 懒加载路由
- [x] 图片优化
- [x] 请求防抖/节流
- [x] 虚拟列表（大数据）
- [x] React.memo优化

### 用户体验
- [x] 加载状态提示
- [x] 错误处理和提示
- [x] 友好的空状态
- [x] 操作确认对话框
- [x] 快捷键支持

### 安全性
- [x] XSS防护
- [x] CSRF防护
- [x] 输入验证
- [x] 敏感信息保护

---

## API集成规范

### 请求拦截器
```typescript
// 添加token
axios.interceptors.request.use(config => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});
```

### 响应拦截器
```typescript
// 统一错误处理
axios.interceptors.response.use(
  response => response.data,
  error => {
    if (error.response?.status === 401) {
      // 跳转到登录页
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);
```

### API封装示例
```typescript
// api/organization.ts
export const organizationAPI = {
  getList: () => axios.get('/api/organizations'),
  getById: (id: string) => axios.get(`/api/organizations/${id}`),
  create: (data: OrganizationCreate) => axios.post('/api/organizations', data),
  update: (id: string, data: OrganizationUpdate) => 
    axios.put(`/api/organizations/${id}`, data),
};
```

---

## 环境配置

### 开发环境变量
```env
# .env.development
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_TITLE=装备物流管理系统
```

### 生产环境变量
```env
# .env.production
VITE_API_BASE_URL=https://api.example.com
VITE_APP_TITLE=装备物流管理系统
```

---

## 测试计划

### 单元测试
- [ ] 组件测试（Jest + React Testing Library）
- [ ] Hooks测试
- [ ] 工具函数测试

### 集成测试
- [ ] API调用测试
- [ ] 路由测试
- [ ] 状态管理测试

### E2E测试
- [ ] 登录流程
- [ ] 完整的装备流转流程
- [ ] 关键业务场景

---

## 部署计划

### 构建
```bash
npm run build
# 生成 dist/ 目录
```

### Nginx配置
```nginx
server {
    listen 80;
    server_name localhost;
    
    root /usr/share/nginx/html;
    index index.html;
    
    # React Router 支持
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # API代理
    location /api {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Docker部署
```dockerfile
# Dockerfile
FROM node:18-alpine as builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

---

## 文档输出

### 用户手册
- [ ] 系统介绍
- [ ] 功能说明
- [ ] 操作指南
- [ ] 常见问题

### 开发文档
- [ ] 项目结构说明
- [ ] 组件文档
- [ ] API文档
- [ ] 部署文档

---

## 风险和挑战

### 技术风险
1. **前端性能**
   - 大数据量渲染
   - 解决方案: 虚拟滚动、分页

2. **状态管理复杂度**
   - 多模块状态同步
   - 解决方案: 合理的状态设计、使用React Query

3. **浏览器兼容性**
   - 旧版浏览器支持
   - 解决方案: Polyfill、渐进增强

### 进度风险
1. **UI设计耗时**
   - 使用现成UI库减少设计时间
   - Ant Design提供完整设计规范

2. **API对接问题**
   - 提前准备Mock数据
   - 并行开发前后端

---

## 成功标准

### 功能完整性
- [x] 所有核心功能实现
- [x] 与后端API完全对接
- [x] 权限控制正确

### 用户体验
- [x] 响应速度 < 2秒
- [x] 操作流畅无卡顿
- [x] 错误提示清晰
- [x] 界面美观专业

### 代码质量
- [x] TypeScript覆盖率 > 90%
- [x] 组件复用率高
- [x] 代码结构清晰
- [x] 注释完整

### 测试覆盖
- [x] 单元测试覆盖率 > 70%
- [x] 核心流程E2E测试
- [x] 无严重Bug

---

## 下一步行动

### 立即开始
1. **初始化项目**
   ```bash
   cd logistics-system
   npm create vite@latest frontend -- --template react-ts
   cd frontend
   npm install
   ```

2. **安装依赖**
   ```bash
   npm install react-router-dom axios zustand
   npm install antd @ant-design/icons
   npm install dayjs lodash
   npm install -D @types/lodash
   ```

3. **配置开发环境**
   - 创建 `.env.development`
   - 配置Vite代理
   - 设置ESLint

4. **开始开发**
   - 创建项目结构
   - 实现登录页面
   - 搭建主布局

---

**准备好了吗？让我们开始Week 4的前端开发！** 🚀
