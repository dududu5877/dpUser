# 调度详情数据库模型说明

## 概述

本模块扩展了原有的调度结果模型，新增了4个模型来存储 `env.display_results()` 输出的详细信息，实现了调度结果的完整数据持久化。

## 新增模型

### 1. SegmentSchedulingDetail (分段调度详情)

存储每个分段的详细调度信息：

- **基本信息**: 分段ID、类型、胎位信息
- **时间信息**: 上胎时间、下胎时间、延期天数
- **属性信息**: 长度、宽度、重量、建造周期、产值
- **组合分段**: 支持组合分段的子分段信息存储

**主要字段**:
```python
segment_id = models.CharField(max_length=100, verbose_name='分段ID')
segment_type = models.CharField(choices=[('normal', '普通分段'), ('combined', '组合分段')])
mold_position_id = models.CharField(max_length=100, verbose_name='胎位ID')
scheduled_start_time = models.DateTimeField(verbose_name='上胎时间')
scheduled_finish_time = models.DateTimeField(verbose_name='下胎时间')
delay_days = models.IntegerField(default=0, verbose_name='延期天数')
is_on_time = models.BooleanField(default=True, verbose_name='是否按时完工')
```

### 2. AbnormalSegment (异常分段)

存储无法调度的分段信息：

- **失败原因**: 无合适胎位、约束违反、资源不足等
- **分段属性**: 用于分析失败原因的属性信息
- **时间窗口**: 最早/最晚开始时间

**主要字段**:
```python
failure_reason = models.CharField(choices=[
    ('no_suitable_position', '无合适胎位'),
    ('constraint_violation', '约束违反'),
    ('resource_insufficient', '资源不足'),
    ('time_conflict', '时间冲突'),
    ('other', '其他原因')
])
failure_details = models.TextField(blank=True, verbose_name='失败详情')
```

### 3. MoldPositionUtilization (胎位利用率)

存储每个胎位的使用情况统计：

- **分配统计**: 分配分段数、总加工时间、总产值
- **时间利用率**: 首次/最后使用时间、空闲时间
- **效率指标**: 平均加工时间、日均产值

**主要字段**:
```python
total_segments_assigned = models.IntegerField(default=0, verbose_name='分配分段总数')
total_processing_time = models.IntegerField(default=0, verbose_name='总加工时间(天)')
total_output_value = models.FloatField(default=0.0, verbose_name='总产值')
utilization_rate = property  # 计算属性：利用率百分比
```

### 4. SchedulingSummary (调度汇总)

存储整体调度效果的统计指标：

- **整体统计**: 总完工时间、平均加工时间、总产值
- **效率指标**: 整体效率、资源利用率、负载均衡指数
- **质量指标**: 按时完工率、平均延期天数
- **约束满足**: 约束违反次数、约束满足率

**主要字段**:
```python
overall_efficiency = models.FloatField(verbose_name='整体效率')
resource_utilization_rate = models.FloatField(verbose_name='资源利用率')
load_balance_index = models.FloatField(verbose_name='负载均衡指数')
on_time_completion_rate = models.FloatField(verbose_name='按时完工率')
constraint_satisfaction_rate = models.FloatField(verbose_name='约束满足率')
```

## 使用方法

### 1. 自动保存（推荐）

在DQN算法运行完成后，系统会自动调用：

```python
# 在main_CGDQN_pytorch_balance.py中已集成
if django_result_id and django_available:
    save_display_results_to_database(
        scheduling_result_id=django_result_id,
        scheduled_segments=scheduled_segments,
        abnormal_segments=abnormal_segments,
        mold_positions=env.mold_positions
    )
```

### 2. 手动调用

```python
from backend.app.services.scheduling_detail_service import SchedulingDetailService

# 创建服务实例
service = SchedulingDetailService(scheduling_result_id)

# 解析并保存数据
service.parse_display_results(scheduled_segments, abnormal_segments, mold_positions)
service.save_to_database()

# 获取保存的数据
details = service.get_scheduling_details()
```

### 3. 便捷函数

```python
from backend.app.services.scheduling_detail_service import save_display_results_to_database

# 一键保存
success = save_display_results_to_database(
    scheduling_result_id=123,
    scheduled_segments=segments,
    abnormal_segments=abnormal,
    mold_positions=positions
)
```

## 数据库关系

```
SchedulingResult (调度结果)
├── segment_details (分段调度详情) → SegmentSchedulingDetail
├── abnormal_segments (异常分段) → AbnormalSegment  
├── position_utilizations (胎位利用率) → MoldPositionUtilization
└── summary (调度汇总) → SchedulingSummary
```

## 索引优化

为提高查询性能，在关键字段上创建了索引：

- `segment_scheduling_details`: scheduling_result + segment_id, mold_position_id, scheduled_start_time
- `abnormal_segments`: scheduling_result + failure_reason, segment_id
- `mold_position_utilizations`: scheduling_result + mold_position_id, total_output_value

## 数据查询示例

### 查询特定调度的所有分段详情
```python
details = SegmentSchedulingDetail.objects.filter(
    scheduling_result_id=scheduling_id
).select_related('scheduling_result')
```

### 查询延期分段
```python
delayed_segments = SegmentSchedulingDetail.objects.filter(
    delay_days__gt=0,
    scheduling_result_id=scheduling_id
)
```

### 查询胎位利用率
```python
utilizations = MoldPositionUtilization.objects.filter(
    scheduling_result_id=scheduling_id
).order_by('-total_output_value')
```

### 查询调度汇总
```python
summary = SchedulingSummary.objects.get(
    scheduling_result_id=scheduling_id
)
print(f"按时完工率: {summary.on_time_completion_rate}%")
print(f"负载均衡指数: {summary.load_balance_index}")
```

## 注意事项

1. **数据完整性**: 使用数据库事务确保数据一致性
2. **错误处理**: 包含完整的异常处理和日志记录
3. **性能优化**: 批量插入和索引优化
4. **扩展性**: 支持组合分段等复杂场景
5. **中文支持**: 所有字段都支持中文显示

## 迁移说明

运行以下命令创建数据库表：

```bash
cd project/backend
python manage.py makemigrations
python manage.py migrate
```

这将创建所有新的数据库表和索引。
