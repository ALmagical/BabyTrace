# BabyTrace 开发文档

## 项目概述

BabyTrace 是一款孕期追踪应用，帮助准父母记录孕期的美好时光。

**当前阶段**: Phase 1 (Week 1-2) - 用户系统 ✅

## 技术架构

```
┌─────────────────┐         ┌─────────────────┐
│   Flutter App   │◄───────►│   FastAPI App   │
│   (Frontend)    │  HTTP   │    (Backend)    │
└─────────────────┘         └────────┬────────┘
                                     │
                              ┌──────▼──────┐
                              │ PostgreSQL  │
                              │  Database   │
                              └─────────────┘
```

## 已完成功能

### ✅ 任务 1: 后端用户认证

- [x] JWT Token 生成和验证 (`app/services/auth.py`)
- [x] 密码 bcrypt 加密 (`passlib + bcrypt`)
- [x] 用户注册 API (`POST /api/v1/users/register`)
- [x] 用户登录 API (`POST /api/v1/users/login`)
- [x] 手机号验证码发送（模拟）(`POST /api/v1/users/verification-code`)
- [x] 手机号验证码登录 (`POST /api/v1/users/login/phone`)

**关键文件**:
- `backend/app/services/auth.py` - 认证服务（JWT + bcrypt）
- `backend/app/api/users.py` - 用户 API 路由
- `backend/app/schemas/user.py` - 用户数据模式
- `backend/app/models/user.py` - 用户数据库模型

### ✅ 任务 2: 数据库迁移

- [x] 配置 Alembic (`alembic.ini`, `alembic/env.py`)
- [x] 创建初始迁移脚本 (`alembic/versions/001_initial_migration.py`)
- [x] 创建所有数据表：
  - `users` - 用户表
  - `pregnancies` - 孕期记录表
  - `weight_logs` - 体重记录表
  - `symptom_logs` - 症状记录表
  - `checkup_records` - 产检记录表

**关键文件**:
- `backend/alembic.ini` - Alembic 配置
- `backend/alembic/env.py` - Alembic 环境配置
- `backend/alembic/versions/001_initial_migration.py` - 初始迁移

### ✅ 任务 3: Flutter 登录页面

- [x] 完善登录 UI（手机号 + 验证码）
- [x] 实现表单验证
- [x] 集成登录 API
- [x] Token 本地存储（flutter_secure_storage）

**关键文件**:
- `frontend/lib/screens/login/login_screen.dart` - 登录页面
- `frontend/lib/providers/auth_provider.dart` - 认证状态管理
- `frontend/lib/services/auth_service.dart` - 认证服务
- `frontend/lib/services/api_client.dart` - HTTP 客户端

## 快速开始

### 1. 启动数据库

```bash
# 使用 Docker 启动 PostgreSQL
docker run -d \
  --name babytrace-db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=babytrace \
  -p 5432:5432 \
  postgres:15
```

### 2. 启动后端

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 设置 DATABASE_URL 和 SECRET_KEY

# 运行数据库迁移
alembic upgrade head

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

访问 API 文档：http://localhost:8000/docs

### 3. 启动前端

```bash
cd frontend

# 安装依赖
flutter pub get

# 配置 API 地址（lib/services/api_client.dart）
# 模拟器：http://10.0.2.2:8000/api/v1
# 真机：http://YOUR_IP:8000/api/v1

# 运行应用
flutter run
```

## API 端点

### 认证相关

| 方法 | 端点 | 描述 | 认证 |
|------|------|------|------|
| POST | `/api/v1/users/register` | 用户注册 | ❌ |
| POST | `/api/v1/users/login` | 邮箱密码登录 | ❌ |
| POST | `/api/v1/users/login/phone` | 手机号验证码登录 | ❌ |
| POST | `/api/v1/users/verification-code` | 发送验证码 | ❌ |
| GET | `/api/v1/users/me` | 获取当前用户 | ✅ |
| PUT | `/api/v1/users/me` | 更新用户信息 | ✅ |

### 请求示例

```bash
# 注册
curl -X POST http://localhost:8000/api/v1/users/register \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"123456","nickname":"测试","phone":"13800138000"}'

# 登录
curl -X POST http://localhost:8000/api/v1/users/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"123456"}'

# 发送验证码（查看控制台获取验证码）
curl -X POST http://localhost:8000/api/v1/users/verification-code \
  -H "Content-Type: application/json" \
  -d '{"phone":"13800138000"}'

# 验证码登录
curl -X POST http://localhost:8000/api/v1/users/login/phone \
  -H "Content-Type: application/json" \
  -d '{"phone":"13800138000","verification_code":"123456"}'

# 获取用户信息（需要 token）
curl -X GET http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 测试

### 后端测试

```bash
cd backend
pytest test_auth.py -v
```

### 前端测试

```bash
cd frontend
flutter test
```

## 数据库表结构

### users
- `id` (UUID, PK)
- `email` (String, Unique)
- `password_hash` (String)
- `nickname` (String, Nullable)
- `avatar_url` (String, Nullable)
- `phone` (String, Nullable)
- `created_at` (DateTime)
- `updated_at` (DateTime, Nullable)

### pregnancies
- `id` (UUID, PK)
- `user_id` (UUID, FK -> users.id)
- `due_date` (Date)
- `start_date` (Date, Nullable)
- `current_week` (Integer)
- `status` (String)
- `baby_name` (String, Nullable)
- `created_at` (DateTime)

### weight_logs, symptom_logs, checkup_records
- 类似结构，关联 `pregnancy_id`

## 安全特性

1. **密码加密**: bcrypt 哈希
2. **JWT 认证**: HS256 算法，30 分钟过期
3. **输入验证**: Pydantic 模式验证
4. **CORS**: 跨域请求控制
5. **安全存储**: flutter_secure_storage 存储 Token

## 遇到的问题及解决方案

### 问题 1: PostgreSQL UUID 生成
**问题**: `uuid_generate_v4()` 需要 uuid-ossp 扩展

**解决**: 
- 在迁移脚本中启用扩展：`CREATE EXTENSION IF NOT EXISTS "uuid-ossp"`
- 或使用 Python 的 `uuid.uuid4()` 在应用层生成

### 问题 2: Flutter 模拟器网络
**问题**: 模拟器无法连接 localhost

**解决**:
- Android 模拟器使用 `10.0.2.2` 代替 `localhost`
- iOS 模拟器使用 `localhost`
- 真机使用电脑 IP 地址

### 问题 3: 验证码短信服务
**问题**: 开发环境无法发送真实短信

**解决**:
- 当前实现将验证码打印到后端控制台
- 生产环境集成阿里云/腾讯云 SMS 服务
- 参考 `VerificationCodeService` 类的注释

## 下一步计划

### Phase 2 (Week 3-4): 孕期记录
- [ ] 创建孕期记录 API
- [ ] 预产期计算
- [ ] 孕周自动更新
- [ ] Flutter 孕期管理页面

### Phase 3 (Week 5-6): 健康数据
- [ ] 体重记录 API
- [ ] 症状记录 API
- [ ] 数据可视化
- [ ] Flutter 健康追踪页面

### Phase 4 (Week 7-8): 产检管理
- [ ] 产检记录 API
- [ ] 产检提醒
- [ ] 报告上传
- [ ] Flutter 产检页面

## 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 许可证

本项目采用 MIT 许可证 - 查看 LICENSE 文件了解详情
