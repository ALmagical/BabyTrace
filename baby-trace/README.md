# BabyTrace 孕期记录 App

<div align="center">

🤰 记录孕期的每一个美好瞬间

[![Flutter](https://img.shields.io/badge/Flutter-3.x-blue)](https://flutter.dev)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green)](https://fastapi.tiangolo.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)](https://www.postgresql.org)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

</div>

## 📱 项目简介

BabyTrace 是一款专为准父母设计的孕期记录应用程序，帮助用户轻松记录孕期的重要时刻、健康状况和宝宝成长历程。

### 核心功能

- ✅ **孕期追踪**: 实时计算孕周，显示宝宝发育情况
- ✅ **体重记录**: 记录体重变化，生成趋势图表
- ✅ **症状管理**: 追踪孕期症状，记录严重程度
- ✅ **产检记录**: 保存检查报告，设置检查提醒
- ✅ **胎动计数**: 记录胎动次数，监测宝宝健康
- ✅ **孕期时刻**: 拍照记录，创建专属回忆录

## 🛠️ 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 前端 | Flutter 3.x | 跨平台移动应用 (iOS/Android) |
| 后端 | Python FastAPI | 高性能 RESTful API |
| 数据库 | PostgreSQL 15 | 关系型数据库 |
| 部署 | Docker | 容器化部署 |

## 📁 项目结构

```
baby-trace/
├── docs/                    # 项目文档
│   ├── README.md           # 项目说明
│   ├── architecture.md     # 架构设计
│   └── database-design.md  # 数据库设计
├── backend/                 # Python FastAPI 后端
│   ├── app/
│   │   ├── api/            # API 路由
│   │   ├── models/         # 数据模型
│   │   ├── schemas/        # Pydantic 模式
│   │   ├── services/       # 业务逻辑
│   │   └── db/             # 数据库配置
│   ├── requirements.txt    # Python 依赖
│   └── Dockerfile
├── frontend/                # Flutter 前端
│   ├── lib/
│   │   ├── screens/        # 页面
│   │   ├── widgets/        # 组件
│   │   ├── models/         # 数据模型
│   │   ├── providers/      # 状态管理
│   │   ├── services/       # API 服务
│   │   └── utils/          # 工具类
│   ├── pubspec.yaml        # Flutter 依赖
│   └── Dockerfile
└── infrastructure/          # 部署配置
    └── docker/
        ├── docker-compose.yml
        └── init.sql
```

## 🚀 快速开始

### 环境要求

- Flutter SDK 3.x
- Python 3.11+
- PostgreSQL 15+
- Docker & Docker Compose

### 方式一：Docker 启动（推荐）

```bash
cd infrastructure/docker
docker-compose up -d
```

访问：
- API 文档：http://localhost:8000/docs
- pgAdmin: http://localhost:5050

### 方式二：本地开发

#### 后端启动

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 启动服务
uvicorn app.main:app --reload
```

#### 前端启动

```bash
cd frontend

# 获取依赖
flutter pub get

# 运行应用
flutter run
```

## 📅 开发计划

### Phase 1 (第 1-2 周): 基础搭建
- [x] 项目初始化
- [x] 数据库设计
- [ ] 用户认证系统
- [ ] 基础 UI 框架

### Phase 2 (第 3-5 周): 核心功能
- [ ] 孕期记录创建
- [ ] 体重追踪
- [ ] 症状记录
- [ ] 产检记录

### Phase 3 (第 6-7 周): 增强功能
- [ ] 数据可视化图表
- [ ] 孕期时间轴
- [ ] 照片日记
- [ ] 提醒通知

### Phase 4 (第 8-9 周): 完善发布
- [ ] 测试与优化
- [ ] Bug 修复
- [ ] 性能调优
- [ ] 应用商店准备

## 📖 文档

- [项目说明](docs/README.md)
- [架构设计](docs/architecture.md)
- [数据库设计](docs/database-design.md)

## 🤝 贡献指南

欢迎贡献！请遵循以下步骤：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 👥 团队

- 后端开发：Python FastAPI
- 前端开发：Flutter
- 数据库设计：PostgreSQL

## 📞 联系方式

如有问题或建议，请提交 Issue 或联系开发团队。

---

<div align="center">

**Made with ❤️ for expecting parents**

</div>
