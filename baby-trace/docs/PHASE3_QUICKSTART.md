# Phase 3 快速开始指南

## 环境准备

### 1. 数据库迁移

```bash
cd /home/admin/.openclaw/workspace/baby-trace/backend

# 激活虚拟环境（如果有）
source venv/bin/activate

# 运行数据库迁移
alembic upgrade head

# 验证迁移
alembic current
# 应该显示：003_add_health_tracking_tables (head)
```

### 2. 安装 Flutter 依赖

```bash
cd /home/admin/.openclaw/workspace/baby-trace/frontend

# 获取依赖
flutter pub get

# 检查依赖
flutter pub deps
```

### 3. 启动后端服务

```bash
cd backend

# 开发模式
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 或使用 gunicorn（生产环境）
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

访问 http://localhost:8000/docs 查看 API 文档。

---

## 功能测试

### 测试体重记录

#### 1. 创建体重记录
```bash
curl -X POST http://localhost:8000/api/v1/records/weight \
  -H "Content-Type: application/json" \
  -d '{
    "pregnancy_id": "YOUR_PREGNANCY_ID",
    "weight": 65.5,
    "unit": "kg",
    "recorded_at": "2026-03-21",
    "notes": "晨起空腹"
  }'
```

#### 2. 获取体重列表
```bash
curl "http://localhost:8000/api/v1/records/weight?pregnancy_id=YOUR_PREGNANCY_ID"
```

#### 3. 获取体重统计
```bash
curl "http://localhost:8000/api/v1/records/weight/stats?pregnancy_id=YOUR_PREGNANCY_ID"
```

响应示例：
```json
{
  "total_records": 5,
  "first_weight": 60.0,
  "last_weight": 65.5,
  "total_gain": 5.5,
  "weekly_gain": 0.5,
  "average_weekly_gain": 0.46,
  "min_weight": 60.0,
  "max_weight": 65.5,
  "recommended_gain_range": {
    "total_gain_min": 11.5,
    "total_gain_max": 16.0,
    "current_recommended_min": 3.2,
    "current_recommended_max": 5.8,
    "weekly_gain": 0.42
  },
  "current_week": 24
}
```

---

### 测试产检记录

#### 1. 创建产检记录
```bash
curl -X POST http://localhost:8000/api/v1/records/checkup \
  -H "Content-Type: application/json" \
  -d '{
    "pregnancy_id": "YOUR_PREGNANCY_ID",
    "checkup_type": "NT 检查",
    "hospital": "市妇幼保健院",
    "doctor": "张医生",
    "gestational_week": 12,
    "baby_heartbeat": 150,
    "fundal_height": 12.5,
    "blood_pressure": "110/70",
    "ultrasound_findings": "胎儿发育正常，NT 值 1.2mm",
    "recommendations": "继续补充叶酸，预约唐筛",
    "next_checkup_date": "2026-04-04",
    "recorded_at": "2026-03-21"
  }'
```

#### 2. 获取产检模板
```bash
curl "http://localhost:8000/api/v1/records/checkup/templates?common_only=true"
```

---

### 测试胎动计数

#### 1. 创建胎动记录
```bash
curl -X POST http://localhost:8000/api/v1/records/baby-kick \
  -H "Content-Type: application/json" \
  -d '{
    "pregnancy_id": "YOUR_PREGNANCY_ID",
    "kick_count": 15,
    "duration_minutes": 60,
    "session_type": "timed",
    "start_time": "2026-03-21T10:00:00+08:00",
    "end_time": "2026-03-21T11:00:00+08:00",
    "notes": "宝宝很活跃"
  }'
```

#### 2. 获取胎动统计
```bash
curl "http://localhost:8000/api/v1/records/baby-kick/stats?pregnancy_id=YOUR_PREGNANCY_ID"
```

响应示例：
```json
{
  "total_sessions": 10,
  "total_kicks": 150,
  "average_kicks_per_hour": 15.0,
  "average_daily_kicks": 12.5,
  "last_24h_kicks": 18,
  "last_7d_average": 14.2,
  "trend": "stable",
  "warning": null
}
```

---

### 测试宫缩计时

#### 1. 创建宫缩记录
```bash
curl -X POST http://localhost:8000/api/v1/records/contraction \
  -H "Content-Type: application/json" \
  -d '{
    "pregnancy_id": "YOUR_PREGNANCY_ID",
    "start_time": "2026-03-21T14:30:00+08:00",
    "end_time": "2026-03-21T14:31:00+08:00",
    "duration_seconds": 60,
    "intensity": 6,
    "notes": "轻微宫缩"
  }'
```

#### 2. 获取宫缩统计
```bash
curl "http://localhost:8000/api/v1/records/contraction/stats?pregnancy_id=YOUR_PREGNANCY_ID"
```

响应示例：
```json
{
  "total_contractions": 8,
  "active_contractions": 0,
  "average_duration_seconds": 55.0,
  "average_interval_seconds": 600.0,
  "average_intensity": 5.5,
  "regular_pattern": false,
  "labor_warning": null,
  "last_hour_count": 1,
  "pattern_description": "不规律宫缩"
}
```

---

## Flutter 应用测试

### 1. 启动应用

```bash
cd frontend

# Android
flutter run

# iOS
flutter run

# Web
flutter run -d chrome
```

### 2. 测试流程

#### 体重记录测试
1. 登录账户
2. 点击底部导航栏"记录"
3. 选择"体重记录"卡片
4. 点击右下角"+"按钮
5. 输入体重（如：65.5），选择单位（kg/斤）
6. 选择日期，添加备注
7. 点击"保存记录"
8. 验证列表显示和图表切换

#### 产检记录测试
1. 进入"产检记录"
2. 点击右上角"+"按钮
3. 填写产检信息：
   - 产检类型：NT 检查
   - 医院：市妇幼保健院
   - 孕周：12
   - 胎心率：150
4. 添加医生建议
5. 设置下次产检日期
6. 保存并查看详情

#### 胎动计数测试
1. 进入"胎动计数"
2. 选择计数时长（60 分钟）
3. 点击"开始计数"
4. 每次感觉胎动点击大按钮
5. 观察计数和频率显示
6. 结束后自动保存
7. 查看统计数据和历史记录

#### 宫缩计时测试
1. 进入"宫缩计时"
2. 选择强度等级（1-10）
3. 点击"开始宫缩"按钮
4. 等待宫缩结束（模拟）
5. 点击"结束宫缩"
6. 查看统计和规律性分析

---

## 常见问题

### Q1: 迁移失败怎么办？

```bash
# 检查当前迁移状态
alembic current

# 如果是空的，从头开始
alembic upgrade head

# 如果有错误，查看错误信息
# 通常是数据库连接问题或表已存在
```

### Q2: Flutter 依赖冲突？

```bash
# 清理缓存
flutter clean
flutter pub cache repair

# 重新获取依赖
flutter pub get
```

### Q3: API 返回 404？

检查：
1. 后端服务是否启动
2. URL 路径是否正确（注意 `/api/v1/records/` 前缀）
3. pregnancy_id 是否有效

### Q4: 图表不显示？

检查：
1. fl_chart 依赖是否安装
2. 数据是否至少 2 条记录
3. Flutter 版本兼容性

---

## 性能优化建议

### 数据库
```sql
-- 定期分析表
ANALYZE weight_logs;
ANALYZE checkup_records;
ANALYZE baby_kick_counts;
ANALYZE contraction_records;

-- 查看索引使用情况
EXPLAIN ANALYZE SELECT * FROM weight_logs 
WHERE pregnancy_id = 'xxx' 
ORDER BY recorded_at DESC;
```

### API 缓存
```python
# 对于统计数据，可以添加缓存
from functools import lru_cache

@lru_cache(maxsize=100)
def get_weight_stats_cached(pregnancy_id: str):
    # ... 统计计算逻辑
```

### Flutter 优化
```dart
// 使用 const 构造函数
const WeightScreen();

// 避免不必要的 rebuild
// 使用 ValueListenableBuilder 或 Selector
```

---

## 数据备份

### 导出数据库
```bash
# PostgreSQL
pg_dump -U postgres babytrace > backup_$(date +%Y%m%d).sql

# 恢复
psql -U postgres babytrace < backup_20260321.sql
```

### 导出数据
```bash
# 导出体重记录
curl "http://localhost:8000/api/v1/records/weight?pregnancy_id=xxx" \
  | jq '.' > weight_export.json

# 导出产检记录
curl "http://localhost:8000/api/v1/records/checkup?pregnancy_id=xxx" \
  | jq '.' > checkup_export.json
```

---

## 安全注意事项

1. **生产环境**:
   - 使用 HTTPS
   - 配置 CORS 白名单
   - 启用 JWT 认证
   - 设置合理的 rate limit

2. **数据隐私**:
   - 健康数据加密存储
   - 定期备份
   - 访问日志记录

3. **API 安全**:
   ```python
   # 添加认证依赖
   async def get_current_user(
       token: str = Depends(oauth2_scheme),
       db: Session = Depends(get_db)
   ):
       # ... 验证逻辑
   ```

---

## 联系支持

遇到问题？

1. 查看日志：`tail -f backend/logs/app.log`
2. 检查文档：http://localhost:8000/docs
3. 查看 Phase 3 完成报告：`docs/PHASE3_COMPLETION_REPORT.md`

---

**祝开发顺利！** 🚀
