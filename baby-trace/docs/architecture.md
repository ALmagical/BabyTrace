# BabyTrace 系统架构设计

## 整体架构

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Flutter App   │────▶│   FastAPI       │────▶│  PostgreSQL     │
│   (Frontend)    │◀────│   (Backend)     │◀────│  (Database)     │
└─────────────────┘     └─────────────────┘     └─────────────────┘
         │                       │
         │                       │
         ▼                       ▼
┌─────────────────┐     ┌─────────────────┐
│   Local Cache   │     │   Docker        │
│   (SQLite)      │     │   (Deployment)  │
└─────────────────┘     └─────────────────┘
```

## 技术选型

### 前端 (Flutter)

- **状态管理**: Provider / Riverpod
- **本地存储**: Hive / SharedPreferences
- **网络请求**: Dio
- **图表**: Fl_chart
- **图片处理**: image_picker, cached_network_image

### 后端 (FastAPI)

- **框架**: FastAPI
- **ORM**: SQLAlchemy (Async)
- **认证**: JWT (PyJWT)
- **验证**: Pydantic
- **数据库迁移**: Alembic
- **测试**: pytest

### 数据库 (PostgreSQL)

- **版本**: 15+
- **连接池**: PgBouncer (可选)
- **备份**: pg_dump 定时任务

## API 设计原则

### RESTful 规范

```
GET    /api/v1/users          # 获取用户列表
GET    /api/v1/users/{id}     # 获取单个用户
POST   /api/v1/users          # 创建用户
PUT    /api/v1/users/{id}     # 更新用户
DELETE /api/v1/users/{id}     # 删除用户
```

### 响应格式

```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

### 错误处理

```json
{
  "code": 400,
  "message": "Invalid request",
  "details": []
}
```

## 安全设计

### 认证流程

1. 用户登录获取 JWT Token
2. Token 存储在本地安全存储
3. 每次请求携带 Authorization Header
4. Token 过期自动刷新

### 数据加密

- 密码：bcrypt 哈希
- 敏感数据：AES 加密
- 传输：HTTPS/TLS

## 性能优化

### 后端

- 数据库连接池
- Redis 缓存 (可选)
- 异步 I/O 操作
- 查询优化 (索引)

### 前端

- 图片懒加载
- 列表分页
- 本地缓存
- 按需加载

## 监控与日志

- **日志**: structlog + JSON 格式
- **监控**: Prometheus + Grafana (可选)
- **错误追踪**: Sentry (可选)

## 扩展性考虑

1. **微服务拆分**: 用户服务、记录服务、通知服务
2. **消息队列**: RabbitMQ/Redis Streams (未来)
3. **CDN**: 图片/静态资源加速
4. **多租户**: 支持多机构部署
