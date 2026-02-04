# 装备物流管理系统 - 前端

基于 React + TypeScript + Ant Design 构建的装备物流管理系统前端应用。

## 技术栈

- **React 18** - UI框架
- **TypeScript** - 类型安全
- **Vite** - 构建工具
- **Ant Design** - UI组件库
- **React Router** - 路由管理
- **Zustand** - 状态管理
- **React Query** - 数据获取和缓存
- **Axios** - HTTP客户端

## 快速开始

### 安装依赖

```bash
npm install
```

### 开发模式

```bash
npm run dev
```

应用将在 http://localhost:3000 启动

### 构建生产版本

```bash
npm run build
```

### 预览生产构建

```bash
npm run preview
```

## 项目结构

```
src/
├── api/              # API请求封装
├── assets/           # 静态资源
├── components/       # 组件
│   ├── Auth/        # 认证组件
│   ├── Common/      # 通用组件
│   └── Layout/      # 布局组件
├── hooks/            # 自定义Hooks
├── pages/            # 页面组件
│   ├── Dashboard/   # 首页
│   ├── Login/       # 登录页
│   ├── Organization/# 编制管理
│   ├── Equipment/   # 装备目录
│   ├── Inventory/   # 库存管理
│   └── Transfer/    # 装备流转
├── store/            # 状态管理
├── types/            # TypeScript类型定义
├── utils/            # 工具函数
├── App.tsx           # 根组件
└── main.tsx          # 入口文件
```

## 环境变量

创建 `.env.development` 文件：

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_TITLE=装备物流管理系统
```

## API文档

后端API文档地址：http://localhost:8000/docs

## 默认测试账号

- 管理员: `admin` / `admin123`
- 大队长: `brigade_leader` / `password123`

## 功能模块

- ✅ 用户登录/认证
- ✅ 主布局框架
- ✅ 首页仪表板
- 🚧 编制管理
- 🚧 装备目录管理
- 🚧 库存管理
- 🚧 装备流转

## 开发规范

- 使用 TypeScript 进行类型检查
- 遵循 ESLint 代码规范
- 组件使用函数式组件 + Hooks
- 使用 CSS Modules 或 styled-components

## License

MIT
