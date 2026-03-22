# BabyTrace Phase 2 - 孕期记录功能

## 开发完成时间
2024-01-15

## 概述
Phase 2 实现了完整的孕期档案管理功能，包括孕期记录 CRUD、预产期计算、孕周自动更新、以及 40 周孕期里程碑数据。

---

## 任务完成情况

### ✅ 任务 1: 孕期档案 API

#### 1.1 CRUD API 端点

所有端点都需要 JWT 认证（通过 `Authorization: Bearer <token>` 头）

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | `/api/v1/pregnancies/` | 创建孕期档案 |
| GET | `/api/v1/pregnancies/` | 获取用户的所有孕期记录 |
| GET | `/api/v1/pregnancies/{id}` | 获取单个孕期记录 |
| PUT | `/api/v1/pregnancies/{id}` | 更新孕期记录 |
| DELETE | `/api/v1/pregnancies/{id}` | 删除孕期记录 |

#### 1.2 预产期计算逻辑

**Naegele 法则实现：**
```python
预产期 = 末次月经日期 + 280 天 (40 周)
```

**当前孕周计算：**
```python
孕周 = (当前日期 - 末次月经日期) // 7 + 1
孕天 = (当前日期 - 末次月经日期) % 7
```

**孕期阶段划分：**
- 孕早期（early）：1-12 周
- 孕中期（middle）：13-27 周
- 孕晚期（late）：28-40 周

#### 1.3 孕周更新策略

采用**动态计算**方式，每次查询时实时计算孕周，确保数据准确性：

```python
# 在每次获取孕期记录时自动更新
PregnancyService.update_pregnancy_week(db, pregnancy)
```

优势：
- 不需要定时任务
- 数据始终准确
- 减少数据库写入

---

### ✅ 任务 2: 孕期里程碑

#### 2.1 里程碑数据表

**表结构：**
```sql
CREATE TABLE pregnancy_milestones (
    id UUID PRIMARY KEY,
    week INTEGER UNIQUE NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    baby_size_comparison VARCHAR(100),
    baby_length_cm INTEGER,
    baby_weight_grams INTEGER,
    development_highlights TEXT,
    mom_changes TEXT,
    checkup_reminders TEXT,
    created_at DATE DEFAULT CURRENT_DATE,
    updated_at DATE DEFAULT CURRENT_DATE
);
```

#### 2.2 预置 40 周里程碑数据

已预置完整的 40 周数据，包括：
- 每周标题和描述
- 宝宝大小对比（如"玉米"、"苹果"等）
- 身长和体重参考值
- 发育重点
- 妈妈身体变化
- 产检提醒

**示例数据：**
- Week 1: 月经期
- Week 5: 心脏开始跳动
- Week 12: 孕早期结束
- Week 20: 孕期过半（玉米大小）
- Week 24: 可存活
- Week 37: 足月
- Week 40: 预产期

#### 2.3 里程碑 API

| 方法 | 端点 | 描述 |
|------|------|------|
| GET | `/api/v1/pregnancies/{id}/milestone` | 获取当前孕周的里程碑 |
| GET | `/api/v1/pregnancies/milestones/{week}` | 获取指定孕周的里程碑 |
| GET | `/api/v1/pregnancies/stages/{stage}` | 获取孕期阶段信息 |

---

### ✅ 任务 3: Flutter 孕期管理页面

#### 3.1 孕期档案创建页面

**文件：** `frontend/lib/screens/pregnancy/create_pregnancy_screen.dart`

**功能：**
- ✅ 末次月经日期选择器
- ✅ 宝宝小名输入（可选）
- ✅ 预产期自动计算并实时显示
- ✅ 表单验证
- ✅ 加载状态显示

**UI 特点：**
- 温馨的粉紫色主题
- 清晰的表单布局
- 日期选择后即时显示预产期预览
- 友好的错误提示

#### 3.2 孕期详情页面

**文件：** `frontend/lib/screens/pregnancy/pregnancy_detail_screen.dart`

**功能模块：**
1. **孕周卡片** - 大字号显示当前孕周和天数
2. **预产期倒计时** - 显示预产期和剩余天数
3. **孕期阶段提示** - 当前阶段说明和注意事项
4. **宝宝大小卡片** - 水果/蔬菜对比 + 身长体重
5. **里程碑信息** - 本周发育重点和妈妈变化
6. **产检提醒** - 近期重要检查项目

**交互：**
- 下拉刷新更新数据
- 右上角菜单支持编辑和删除
- 删除前二次确认

#### 3.3 孕期列表页面

**文件：** `frontend/lib/screens/pregnancy/pregnancy_screen.dart`

**功能：**
- 显示所有孕期档案卡片
- 空状态引导创建
- 支持多胎管理
- 卡片显示关键信息（孕周、预产期、倒计时）

#### 3.4 API 集成

**更新的服务层：**
- `frontend/lib/services/pregnancy_service.dart` - 完整的 CRUD 操作
- `frontend/lib/providers/pregnancy_provider.dart` - 状态管理

**更新的模型：**
- `frontend/lib/models/pregnancy.dart` - 新增字段和辅助方法
- `frontend/lib/models/milestone.dart` - 里程碑模型

---

### ✅ 任务 4: 数据库迁移

#### 4.1 迁移脚本

**文件：** `backend/alembic/versions/002_add_pregnancy_milestones.py`

**变更内容：**
1. 添加 `last_period_date` 字段到 pregnancies 表
2. 移除旧的 `start_date` 字段
3. 添加 `updated_at` 字段
4. 创建 `pregnancy_milestones` 表
5. 预置 40 周里程碑数据

#### 4.2 索引优化

```sql
-- pregnancies 表
CREATE INDEX ix_pregnancies_user_id ON pregnancies(user_id);

-- milestones 表
CREATE UNIQUE INDEX ix_pregnancy_milestones_week ON pregnancy_milestones(week);
```

---

## 关键实现说明

### 1. 孕周计算服务

**文件：** `backend/app/services/pregnancy_service.py`

核心方法：
```python
# 计算预产期
calculate_due_date(last_period_date)

# 计算当前孕周和天数
calculate_current_week_and_day(last_period_date, reference_date)

# 获取孕期阶段
get_pregnancy_stage(week)

# 获取里程碑
get_milestone(db, week)
```

### 2. JWT 认证集成

所有孕期 API 都需要认证，确保用户只能访问自己的数据：

```python
@router.post("/")
async def create_pregnancy(
    pregnancy_data: PregnancyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)  # ← 认证
):
    # current_user.id 自动关联
```

### 3. 数据验证

**后端验证：**
- 末次月经日期必填
- 宝宝小名只能包含中文、英文、数字
- 状态只能是 active/completed/terminated

**前端验证：**
- 日期选择器限制范围（过去 300 天内）
- 表单实时验证
- 友好的错误提示

### 4. 响应数据结构

**PregnancyResponse：**
```json
{
  "id": "uuid",
  "user_id": "uuid",
  "due_date": "2024-10-15",
  "last_period_date": "2024-01-10",
  "current_week": 15,
  "current_day": 3,
  "pregnancy_stage": "middle",
  "days_until_due": 175,
  "status": "active",
  "baby_name": "小宝贝",
  "created_at": "2024-01-10T10:00:00Z"
}
```

---

## 测试方法

### 1. 后端单元测试

**运行测试：**
```bash
cd backend
pytest test_pregnancy_api.py -v
```

**测试覆盖：**
- ✅ 创建孕期档案
- ✅ 列出所有档案
- ✅ 获取单个档案
- ✅ 更新档案
- ✅ 删除档案
- ✅ 获取里程碑
- ✅ 按周获取里程碑
- ✅ 获取阶段信息
- ✅ 孕周计算准确性

### 2. 手动 API 测试

**使用 curl 测试创建：**
```bash
# 先登录获取 token
curl -X POST http://localhost:8000/api/v1/users/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password"}'

# 创建孕期档案
curl -X POST http://localhost:8000/api/v1/pregnancies/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "last_period_date": "2024-01-01",
    "baby_name": "测试宝宝"
  }'
```

### 3. Flutter 集成测试

**运行测试：**
```bash
cd frontend
flutter test
```

**手动测试步骤：**
1. 登录应用
2. 进入"孕期"标签页
3. 点击"+"创建档案
4. 选择末次月经日期
5. 输入宝宝小名
6. 确认预产期计算正确
7. 查看详情页各卡片信息
8. 测试下拉刷新
9. 测试删除功能

---

## 遇到的问题及解决方案

### 问题 1: 孕周计算边界情况

**问题：** 末次月经日期为未来日期时如何处理？

**解决：** 
```python
if days_elapsed < 0:
    return 0, 0  # 返回孕周 0
```

### 问题 2: 孕周上限

**问题：** 超过 40 周后如何显示？

**解决：** 
```python
week = min(days_elapsed // 7 + 1, 40)  # 限制最大 40 周
```

### 问题 3: 里程碑数据缺失

**问题：** 如果某周没有里程碑数据怎么办？

**解决：** 
```python
if not milestone:
    raise HTTPException(
        status_code=404,
        detail="该孕周的里程碑信息暂不可用"
    )
```

### 问题 4: Flutter 日期格式化

**问题：** Dart 的日期格式化需要额外配置

**解决：** 
在 `pubspec.yaml` 添加 `intl` 依赖：
```yaml
dependencies:
  intl: ^0.18.0
```

### 问题 5: 多孕期档案管理

**问题：** 用户可能有多个孕期记录（如双胞胎、多次怀孕）

**解决：** 
- 支持创建多个档案
- 列表按创建时间倒序排列
- 每个档案独立管理

---

## 文件清单

### 后端文件
```
backend/
├── app/
│   ├── models/
│   │   ├── pregnancy.py (更新)
│   │   └── milestone.py (新增)
│   ├── schemas/
│   │   └── pregnancy.py (新增)
│   ├── services/
│   │   └── pregnancy_service.py (新增)
│   └── api/
│       └── pregnancies.py (重写)
├── alembic/
│   └── versions/
│       └── 002_add_pregnancy_milestones.py (新增)
└── test_pregnancy_api.py (新增)
```

### 前端文件
```
frontend/
├── lib/
│   ├── models/
│   │   ├── pregnancy.dart (更新)
│   │   └── milestone.dart (新增)
│   ├── services/
│   │   └── pregnancy_service.dart (重写)
│   ├── providers/
│   │   └── pregnancy_provider.dart (重写)
│   └── screens/pregnancy/
│       ├── pregnancy_screen.dart (重写)
│       ├── create_pregnancy_screen.dart (新增)
│       └── pregnancy_detail_screen.dart (新增)
```

---

## 下一步计划 (Phase 3)

1. **体重记录功能** - 体重曲线图表
2. **产检记录功能** - 检查报告上传和管理
3. **胎动记录功能** - 胎动计数器
4. **宫缩记录功能** - 宫缩计时器
5. **孕期提醒功能** - 自定义提醒设置
6. **数据导出功能** - 导出为 PDF 报告

---

## 技术栈

- **后端:** FastAPI + SQLAlchemy + PostgreSQL
- **前端:** Flutter + Provider
- **认证:** JWT
- **数据库迁移:** Alembic
- **测试:** pytest + Flutter test

---

## 开发者

BabyTrace 开发团队
Phase 2 完成于 2024-01-15
