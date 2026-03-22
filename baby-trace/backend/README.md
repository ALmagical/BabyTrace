# BabyTrace Backend

FastAPI + PostgreSQL 后端服务

## 技术栈

- **Framework**: FastAPI 0.109.0
- **Database**: PostgreSQL + SQLAlchemy 2.0
- **Authentication**: JWT (python-jose) + bcrypt
- **Migration**: Alembic

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，设置数据库连接和 SECRET_KEY
```

生成安全的 SECRET_KEY：
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 3. 数据库迁移

```bash
# 升级数据库到最新版本
alembic upgrade head

# 查看当前版本
alembic current

# 创建新迁移
alembic revision --autogenerate -m "Description"
```

### 4. 启动服务

```bash
# 开发模式
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 生产模式
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API 文档

启动服务后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API 端点

### 用户认证

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | `/api/v1/users/register` | 用户注册 |
| POST | `/api/v1/users/login` | 邮箱密码登录 |
| POST | `/api/v1/users/login/phone` | 手机号验证码登录 |
| POST | `/api/v1/users/verification-code` | 发送验证码 |
| GET | `/api/v1/users/me` | 获取当前用户信息 |
| PUT | `/api/v1/users/me` | 更新用户信息 |

### 请求示例

#### 注册
```bash
curl -X POST "http://localhost:8000/api/v1/users/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123",
    "nickname": "测试用户",
    "phone": "13800138000"
  }'
```

#### 登录
```bash
curl -X POST "http://localhost:8000/api/v1/users/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

#### 手机号登录
```bash
# 1. 发送验证码
curl -X POST "http://localhost:8000/api/v1/users/verification-code" \
  -H "Content-Type: application/json" \
  -d '{"phone": "13800138000"}'

# 2. 登录（验证码会打印到后端控制台）
curl -X POST "http://localhost:8000/api/v1/users/login/phone" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "13800138000",
    "verification_code": "123456"
  }'
```

## 测试

```bash
# 运行测试
pytest

# 带覆盖率
pytest --cov=app
```

## 项目结构

```
backend/
├── app/
│   ├── api/           # API 路由
│   ├── db/            # 数据库配置
│   ├── models/        # SQLAlchemy 模型
│   ├── schemas/       # Pydantic 模式
│   ├── services/      # 业务逻辑
│   ├── config.py      # 配置
│   └── main.py        # 应用入口
├── alembic/           # 数据库迁移
├── requirements.txt   # 依赖
└── .env.example       # 环境变量示例
```

## 安全注意事项

1. **生产环境必须修改**：
   - `SECRET_KEY` - 使用强随机密钥
   - `DATABASE_URL` - 使用生产数据库
   - `DEBUG = False`
   - `CORS_ORIGINS` - 限制允许的源

2. **密码安全**：
   - 使用 bcrypt 加密
   - 最小长度 6 位（建议生产环境提高）

3. **JWT Token**：
   - 默认 30 分钟过期
   - 生产环境考虑使用 refresh token

## 常见问题

### Q: 验证码收不到？
A: 当前是模拟实现，验证码会打印到后端控制台日志。生产环境需要集成短信服务（阿里云、腾讯云等）。

### Q: 数据库连接失败？
A: 确保 PostgreSQL 正在运行，并且 `.env` 文件中的 `DATABASE_URL` 配置正确。

### Q: 迁移失败？
A: 检查数据库连接，确保 `alembic` 版本与代码匹配。可以删除 `alembic/versions/` 中的迁移文件重新生成。
