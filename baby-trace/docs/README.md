# BabyTrace 孕期记录 App

## 项目概述

BabyTrace 是一款专为准父母设计的孕期记录应用程序，帮助用户记录孕期的重要时刻、健康状况和宝宝成长历程。

## 技术栈

- **前端**: Flutter (跨平台移动应用)
- **后端**: Python FastAPI (高性能 RESTful API)
- **数据库**: PostgreSQL (关系型数据库)
- **部署**: Docker 容器化

## 开发目标

在 **9 周** 内完成 MVP (最小可行产品) 开发，核心功能包括：

### MVP 功能范围

1. **用户管理**
   - 注册/登录
   - 个人信息管理
   - 预产期设置

2. **孕期记录**
   - 体重记录
   - 症状追踪
   - 检查记录
   - 胎动记录

3. **时间轴**
   - 孕周计算
   - 重要里程碑
   - 照片日记

4. **数据可视化**
   - 体重变化曲线
   - 检查报告汇总

## 项目结构

```
baby-trace/
├── docs/              # 项目文档
│   ├── README.md
│   ├── architecture.md
│   └── database-design.md
├── backend/           # Python FastAPI 后端
├── frontend/          # Flutter 前端
└── infrastructure/    # 部署配置
    └── docker/
```

## 快速开始

### 后端启动

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### 前端启动

```bash
cd frontend
flutter pub get
flutter run
```

### Docker 部署

```bash
cd infrastructure/docker
docker-compose up -d
```

## 开发周期

| 阶段 | 周数 | 目标 |
|------|------|------|
| Phase 1 | 1-2 周 | 项目搭建、用户系统 |
| Phase 2 | 3-5 周 | 核心记录功能 |
| Phase 3 | 6-7 周 | 数据可视化、时间轴 |
| Phase 4 | 8-9 周 | 测试、优化、部署 |

## 团队成员

- 后端开发：Python FastAPI
- 前端开发：Flutter
- 数据库设计：PostgreSQL

## 许可证

MIT License
