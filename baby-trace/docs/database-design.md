# BabyTrace 数据库设计文档

## ER 图

```
┌──────────────────┐       ┌──────────────────┐
│      users       │       │   pregnancies    │
├──────────────────┤       ├──────────────────┤
│ id (PK)          │◀──────│ id (PK)          │
│ email            │       │ user_id (FK)     │
│ password_hash    │   1:1 │ due_date         │
│ nickname         │       │ start_date       │
│ avatar_url       │       │ current_week     │
│ created_at       │       │ status           │
│ updated_at       │       │ created_at       │
└──────────────────┘       └──────────────────┘
                                   │
                                   │ 1:N
                                   ▼
┌──────────────────┐       ┌──────────────────┐
│    weight_logs   │       │   symptom_logs   │
├──────────────────┤       ├──────────────────┤
│ id (PK)          │       │ id (PK)          │
│ pregnancy_id(FK) │       │ pregnancy_id(FK) │
│ weight           │       │ symptom_type     │
│ recorded_at      │       │ severity         │
│ notes            │       │ notes            │
│ created_at       │       │ recorded_at      │
└──────────────────┘       │ created_at       │
                           └──────────────────┘
                                   │
                                   │
┌──────────────────┐       ┌──────────────────┐
│  checkup_records │       │   baby_kicks     │
├──────────────────┤       ├──────────────────┤
│ id (PK)          │       │ id (PK)          │
│ pregnancy_id(FK) │       │ pregnancy_id(FK) │
│ checkup_type     │       │ count            │
│ hospital         │       │ duration         │
│ doctor           │       │ notes            │
│ results          │       │ recorded_at      │
│ report_url       │       │ created_at       │
│ recorded_at      │       └──────────────────┘
│ created_at       │
└──────────────────┘       ┌──────────────────┐
                           │     moments      │
                           ├──────────────────┤
                           │ id (PK)          │
                           │ pregnancy_id(FK) │
                           │ title            │
                           │ content          │
                           │ images           │
                           │ week             │
                           │ created_at       │
                           └──────────────────┘
```

## 数据表详细设计

### 1. users (用户表)

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PRIMARY KEY | 用户唯一标识 |
| email | VARCHAR(255) | UNIQUE, NOT NULL | 邮箱 |
| password_hash | VARCHAR(255) | NOT NULL | 密码哈希 |
| nickname | VARCHAR(100) | | 昵称 |
| avatar_url | VARCHAR(500) | | 头像 URL |
| phone | VARCHAR(20) | | 手机号 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |
| updated_at | TIMESTAMP | DEFAULT NOW() | 更新时间 |

### 2. pregnancies (孕期表)

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PRIMARY KEY | 孕期记录 ID |
| user_id | UUID | FK → users.id | 关联用户 |
| due_date | DATE | NOT NULL | 预产期 |
| start_date | DATE | | 末次月经日期 |
| current_week | INTEGER | | 当前孕周 |
| status | VARCHAR(20) | DEFAULT 'active' | 状态：active/completed |
| baby_name | VARCHAR(50) | | 宝宝小名 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

### 3. weight_logs (体重记录表)

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PRIMARY KEY | 记录 ID |
| pregnancy_id | UUID | FK → pregnancies.id | 关联孕期 |
| weight | DECIMAL(5,2) | NOT NULL | 体重 (kg) |
| recorded_at | DATE | NOT NULL | 记录日期 |
| notes | TEXT | | 备注 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

### 4. symptom_logs (症状记录表)

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PRIMARY KEY | 记录 ID |
| pregnancy_id | UUID | FK → pregnancies.id | 关联孕期 |
| symptom_type | VARCHAR(50) | NOT NULL | 症状类型 |
| severity | INTEGER | 1-5 | 严重程度 |
| notes | TEXT | | 详细描述 |
| recorded_at | TIMESTAMP | DEFAULT NOW() | 记录时间 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

### 5. checkup_records (产检记录表)

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PRIMARY KEY | 记录 ID |
| pregnancy_id | UUID | FK → pregnancies.id | 关联孕期 |
| checkup_type | VARCHAR(100) | | 检查类型 |
| hospital | VARCHAR(200) | | 医院名称 |
| doctor | VARCHAR(100) | | 医生姓名 |
| results | TEXT | | 检查结果 |
| report_url | VARCHAR(500) | | 报告图片 URL |
| recorded_at | DATE | NOT NULL | 检查日期 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

### 6. baby_kicks (胎动记录表)

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PRIMARY KEY | 记录 ID |
| pregnancy_id | UUID | FK → pregnancies.id | 关联孕期 |
| count | INTEGER | NOT NULL | 胎动次数 |
| duration | INTEGER | | 持续时间 (分钟) |
| notes | TEXT | | 备注 |
| recorded_at | TIMESTAMP | DEFAULT NOW() | 记录时间 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

### 7. moments (孕期时刻表)

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PRIMARY KEY | 记录 ID |
| pregnancy_id | UUID | FK → pregnancies.id | 关联孕期 |
| title | VARCHAR(200) | NOT NULL | 标题 |
| content | TEXT | | 内容 |
| images | JSONB | | 图片 URL 数组 |
| week | INTEGER | | 孕周 |
| is_public | BOOLEAN | DEFAULT false | 是否公开 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

## 索引设计

```sql
-- 用户表索引
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_created_at ON users(created_at);

-- 孕期表索引
CREATE INDEX idx_pregnancies_user_id ON pregnancies(user_id);
CREATE INDEX idx_pregnancies_due_date ON pregnancies(due_date);

-- 体重记录索引
CREATE INDEX idx_weight_logs_pregnancy_id ON weight_logs(pregnancy_id);
CREATE INDEX idx_weight_logs_recorded_at ON weight_logs(recorded_at);

-- 症状记录索引
CREATE INDEX idx_symptom_logs_pregnancy_id ON symptom_logs(pregnancy_id);
CREATE INDEX idx_symptom_logs_recorded_at ON symptom_logs(recorded_at);

-- 产检记录索引
CREATE INDEX idx_checkup_records_pregnancy_id ON checkup_records(pregnancy_id);

-- 胎动记录索引
CREATE INDEX idx_baby_kicks_pregnancy_id ON baby_kicks(pregnancy_id);

-- 孕期时刻索引
CREATE INDEX idx_moments_pregnancy_id ON moments(pregnancy_id);
CREATE INDEX idx_moments_week ON moments(week);
```

## 初始化 SQL

```sql
-- 创建扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 创建枚举类型
CREATE TYPE pregnancy_status AS ENUM ('active', 'completed', 'archived');

-- 后续表创建语句...
```

## 数据迁移

使用 Alembic 进行数据库版本管理：

```bash
# 初始化 Alembic
alembic init alembic

# 创建新迁移
alembic revision --autogenerate -m "Initial migration"

# 应用迁移
alembic upgrade head
```
