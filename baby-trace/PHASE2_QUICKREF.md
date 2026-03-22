# Phase 2 快速参考卡

## 🚀 快速启动

```bash
# 1. 数据库迁移
cd backend && ./run_migration.sh

# 2. 启动后端
uvicorn app.main:app --reload

# 3. 启动前端
cd frontend && flutter run

# 4. API 文档
http://localhost:8000/docs
```

---

## 📡 API 端点速查

### 认证端点
```
POST /api/v1/users/register      # 注册
POST /api/v1/users/login         # 登录
```

### 孕期档案端点
```
POST   /api/v1/pregnancies/              # 创建
GET    /api/v1/pregnancies/              # 列表
GET    /api/v1/pregnancies/{id}          # 详情
PUT    /api/v1/pregnancies/{id}          # 更新
DELETE /api/v1/pregnancies/{id}          # 删除
```

### 里程碑端点
```
GET /api/v1/pregnancies/{id}/milestone   # 当前孕周
GET /api/v1/pregnancies/milestones/{week} # 指定孕周
GET /api/v1/pregnancies/stages/{stage}    # 阶段信息
```

---

## 📝 请求示例

### 创建孕期档案
```json
POST /api/v1/pregnancies/
{
  "last_period_date": "2024-01-01",
  "baby_name": "小宝贝"
}
```

### 更新孕期档案
```json
PUT /api/v1/pregnancies/{id}
{
  "baby_name": "新名字",
  "status": "active"
}
```

---

## 📊 响应示例

### 孕期档案响应
```json
{
  "id": "uuid",
  "user_id": "uuid",
  "due_date": "2024-10-08",
  "last_period_date": "2024-01-01",
  "current_week": 15,
  "current_day": 3,
  "pregnancy_stage": "middle",
  "days_until_due": 175,
  "status": "active",
  "baby_name": "小宝贝",
  "created_at": "2024-01-01T10:00:00Z"
}
```

### 里程碑响应
```json
{
  "week": 20,
  "title": "孕期过半",
  "description": "恭喜！孕期已经过半。",
  "baby_size_comparison": "玉米",
  "baby_length_cm": 25,
  "baby_weight_grams": 300,
  "development_highlights": "吞咽羊水，练习呼吸动作",
  "mom_changes": "可能感到呼吸短促",
  "checkup_reminders": "糖耐量检查预约（24-28 周）"
}
```

---

## 🗓️ 孕期阶段划分

| 阶段 | 周数 | 标识 |
|------|------|------|
| 孕早期 | 1-12 周 | `early` |
| 孕中期 | 13-27 周 | `middle` |
| 孕晚期 | 28-40 周 | `late` |

---

## 🧮 计算公式

### 预产期
```
预产期 = 末次月经 + 280 天
```

### 当前孕周
```
孕周 = (今天 - 末次月经) ÷ 7 + 1
孕天 = (今天 - 末次月经) % 7
```

### 剩余天数
```
剩余天数 = 预产期 - 今天
```

---

## 🎯 关键里程碑

| 周数 | 事件 |
|------|------|
| 5 周 | 心脏开始跳动 |
| 12 周 | 孕早期结束，NT 检查 |
| 20 周 | 孕期过半，大排畸 |
| 24 周 | 可存活，糖耐量检查 |
| 28 周 | 孕晚期开始 |
| 37 周 | 足月 |
| 40 周 | 预产期 |

---

## 🧪 测试命令

```bash
# 后端测试
cd backend
pytest test_pregnancy_api.py -v

# 前端测试
cd frontend
flutter test

# 代码检查
pytest --cov=app --cov-report=html
```

---

## 📁 核心文件

### 后端
```
backend/app/
├── models/pregnancy.py       # 数据模型
├── schemas/pregnancy.py      # 验证模式
├── services/pregnancy_service.py  # 业务逻辑
└── api/pregnancies.py        # API 路由
```

### 前端
```
frontend/lib/
├── models/pregnancy.dart     # 数据模型
├── services/pregnancy_service.dart    # API 服务
├── providers/pregnancy_provider.dart  # 状态管理
└── screens/pregnancy/        # 页面组件
```

---

## ⚠️ 常见错误

### 401 Unauthorized
```
原因：未提供或提供无效的 JWT Token
解决：检查 Authorization 头：Bearer <token>
```

### 404 Not Found
```
原因：孕期记录不存在或不属于当前用户
解决：检查 pregnancy_id 是否正确
```

### 400 Bad Request
```
原因：请求数据验证失败
解决：检查 last_period_date 格式 (YYYY-MM-DD)
```

---

## 🔧 开发工具

### 数据库查看
```bash
psql -U postgres -d babytrace
\dt                    # 查看所有表
SELECT * FROM pregnancies LIMIT 5;
SELECT * FROM pregnancy_milestones WHERE week = 20;
```

### Alembic 迁移
```bash
alembic upgrade head    # 升级到最新版本
alembic downgrade -1    # 回退一个版本
alembic current         # 查看当前版本
```

---

## 📞 支持

- 详细文档：`PHASE2_README.md`
- 开发总结：`PHASE2_SUMMARY.md`
- API 文档：http://localhost:8000/docs
- 问题反馈：查看项目 Issues

---

**版本：** Phase 2  
**更新日期：** 2024-01-15  
**状态：** ✅ 完成
