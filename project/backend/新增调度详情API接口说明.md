# 新增调度详情API接口说明

## 概述

为了支持更详细的调度结果分析，我们新增了4个数据表和相应的API接口，用于存储和查询调度过程中的详细信息。

## 新增数据表

### 1. segment_scheduling_details (分段调度详情表)
- **功能**: 存储每个分段的详细调度信息
- **主要字段**: 分段ID、胎位分配、时间安排、延期情况、尺寸信息等
- **用途**: 分析分段调度效果、时间安排合理性

### 2. abnormal_segments (异常分段表)
- **功能**: 存储无法调度的异常分段信息
- **主要字段**: 分段ID、失败原因、约束信息、尺寸信息等
- **用途**: 分析调度失败原因、约束违反情况

### 3. mold_position_utilizations (胎位利用率表)
- **功能**: 存储胎位利用率统计信息
- **主要字段**: 胎位ID、分配分段数、处理时间、产出值、利用率等
- **用途**: 分析胎位使用效率、负载均衡情况

### 4. scheduling_summaries (调度汇总表)
- **功能**: 存储调度结果的汇总统计信息
- **主要字段**: 整体效率、资源利用率、负载均衡指数、按时完工率等
- **用途**: 评估调度算法性能、提供决策支持

## 新增API接口

### 1. 分段调度详情管理
- `GET /api/segment-scheduling-details/` - 获取分段调度详情列表
- `GET /api/segment-scheduling-details/{id}/` - 获取分段调度详情

### 2. 胎位利用率管理
- `GET /api/mold-position-utilizations/` - 获取胎位利用率列表
- `GET /api/mold-position-utilizations/{id}/` - 获取胎位利用率详情

### 3. 异常分段管理
- `GET /api/abnormal-segments/` - 获取异常分段列表

### 4. 调度汇总管理
- `GET /api/scheduling-summaries/` - 获取调度汇总列表
- `GET /api/scheduling-summaries/{id}/` - 获取调度汇总详情



## 数据关系

```
scheduling_results (调度结果表)
    ↑
    | (1:N)
    ↓
├── segment_scheduling_details (分段调度详情表)
├── abnormal_segments (异常分段表)
├── mold_position_utilizations (胎位利用率表)
└── scheduling_summaries (调度汇总表)
```

## 使用场景

### 1. 调度结果分析
- 查看每个分段的详细调度情况
- 分析胎位分配合理性
- 评估时间安排效果

### 2. 性能评估
- 计算整体调度效率
- 分析资源利用率
- 评估负载均衡效果

### 3. 问题诊断
- 识别调度失败的分段
- 分析约束违反原因
- 优化调度策略

### 4. 决策支持
- 提供调度质量指标
- 支持调度方案比较
- 辅助生产计划制定

## 前端集成示例

### 获取完整调度详情
```javascript
const schedulingDetails = await fetch(`/api/scheduling-details/${scheduleId}/`).then(r => r.json());

// 分段调度详情
const segmentDetails = schedulingDetails.data.segment_scheduling_details;
// 异常分段
const abnormalSegments = schedulingDetails.data.abnormal_segments;
// 胎位利用率
const positionUtilizations = schedulingDetails.data.mold_position_utilizations;
// 调度汇总
const summary = schedulingDetails.data.scheduling_summary;
```

### 分页查询分段调度详情
```javascript
const segmentDetails = await fetch(
    `/api/segment-scheduling-details/?scheduling_result_id=${scheduleId}&page=1&page_size=20`
).then(r => r.json());
```

### 查询胎位利用率
```javascript
const positionUtilizations = await fetch(
    `/api/mold-position-utilizations/?scheduling_result_id=${scheduleId}&page=1&page_size=20`
).then(r => r.json());
```

## 数据更新机制

### 1. 自动更新
- 当运行调度算法时，系统自动调用 `save_display_results_to_database` 函数
- 该函数解析 `env.display_results()` 的输出并保存到相应表

### 2. 数据一致性
- 使用外键约束确保数据完整性
- 级联删除确保数据一致性
- 事务处理确保数据原子性

### 3. 时区处理
- 自动将 naive datetime 转换为 aware datetime
- 支持Django时区设置
- 消除时区警告

## 性能优化

### 1. 索引优化
- 为常用查询字段建立索引
- 支持高效的分页查询
- 优化关联查询性能

### 2. 分页支持
- 所有列表接口都支持分页
- 可配置每页记录数
- 返回总记录数和页数信息

### 3. 查询优化
- 支持多种过滤条件
- 灵活的查询参数组合
- 高效的数据库查询

## 注意事项

### 1. 数据量控制
- 建议定期清理历史数据
- 监控表大小增长
- 优化查询性能

### 2. 时区设置
- 确保Django时区配置正确
- 注意时区转换的性能影响
- 保持时间数据的一致性

### 3. 外键约束
- 删除调度结果时会级联删除相关详情
- 注意数据完整性约束
- 避免孤立数据

## 扩展功能

### 1. 统计分析
- 支持更复杂的统计查询
- 提供图表数据接口
- 支持趋势分析

### 2. 导出功能
- 支持Excel导出
- 支持PDF报告生成
- 支持数据备份

### 3. 实时监控
- 支持实时数据更新
- 提供WebSocket接口
- 支持推送通知

## 总结

新增的调度详情API接口为系统提供了更强大的调度结果分析能力，支持：

1. **详细分析**: 查看每个分段的调度详情
2. **性能评估**: 评估调度算法和资源配置效果
3. **问题诊断**: 识别和分析调度失败原因
4. **决策支持**: 提供量化的调度质量指标

这些接口与现有的调度算法无缝集成，为前端提供了丰富的数据展示和分析功能。

## 7. 调度详情管理接口示例

### 7.1 获取分段调度详情列表
**GET** `/api/segment-scheduling-details/`

**查询参数**:
- `page` (可选): 页码，默认1
- `page_size` (可选): 每页数量，默认20
- `scheduling_result_id` (可选): 调度结果ID过滤
- `segment_id` (可选): 分段ID过滤
- `mold_position_id` (可选): 胎位ID过滤

**响应示例**:
```json
{
    "success": true,
    "data": {
        "segment_scheduling_details": [
            {
                "id": 1,
                "segment_id": "SEG001",
                "segment_type": "normal",
                "mold_position_id": "POS001",
                "mold_position_description": "胎位1",
                "scheduled_start_time": "2025-01-27T10:00:00+08:00",
                "scheduled_finish_time": "2025-01-30T10:00:00+08:00",
                "delay_days": 0,
                "is_on_time": true,
                "segment_length": 10.5,
                "segment_width": 8.2,
                "segment_weight": 150.0,
                "building_period": 3,
                "output_value": 100000,
                "created_at": "2025-01-27T10:30:00+08:00"
            }
        ],
        "total": 1,
        "page": 1,
        "page_size": 20,
        "total_pages": 1
    }
}
```

### 7.2 获取分段调度详情
**GET** `/api/segment-scheduling-details/{detail_id}/`

**响应示例**:
```json
{
    "success": true,
    "data": {
        "id": 1,
        "scheduling_result": 1,
        "segment_id": "SEG001",
        "segment_type": "normal",
        "mold_position_id": "POS001",
        "mold_position_description": "胎位1",
        "scheduled_start_time": "2025-01-27T10:00:00+08:00",
        "scheduled_finish_time": "2025-01-30T10:00:00+08:00",
        "delay_days": 0,
        "is_on_time": true,
        "segment_length": 10.5,
        "segment_width": 8.2,
        "segment_weight": 150.0,
        "building_period": 3,
        "output_value": 100000,
        "sub_segments": null,
        "created_at": "2025-01-27T10:30:00+08:00",
        "updated_at": "2025-01-27T10:30:00+08:00"
    }
}
```

### 7.3 获取胎位利用率列表
**GET** `/api/mold-position-utilizations/`

**查询参数**:
- `page` (可选): 页码，默认1
- `page_size` (可选): 每页数量，默认20
- `scheduling_result_id` (可选): 调度结果ID过滤
- `mold_position_id` (可选): 胎位ID过滤

**响应示例**:
```json
{
    "success": true,
    "data": {
        "mold_position_utilizations": [
            {
                "id": 1,
                "mold_position_id": "POS001",
                "mold_position_description": "胎位1",
                "total_segments_assigned": 5,
                "total_processing_time": 15,
                "total_output_value": 500000,
                "first_start_time": "2025-01-27T10:00:00+08:00",
                "last_finish_time": "2025-01-30T10:00:00+08:00",
                "idle_time": 2,
                "average_processing_time": 3.0,
                "value_per_day": 166666.67,
                "utilization_rate": 85.7,
                "created_at": "2025-01-27T10:30:00+08:00"
            }
        ],
        "total": 1,
        "page": 1,
        "page_size": 20,
        "total_pages": 1
    }
}
```

### 7.4 获取胎位利用率详情
**GET** `/api/mold-position-utilizations/{utilization_id}/`

**响应示例**:
```json
{
    "success": true,
    "data": {
        "id": 1,
        "scheduling_result": 1,
        "mold_position_id": "POS001",
        "mold_position_description": "胎位1",
        "total_segments_assigned": 5,
        "total_processing_time": 15,
        "total_output_value": 500000,
        "first_start_time": "2025-01-27T10:00:00+08:00",
        "last_finish_time": "2025-01-30T10:00:00+08:00",
        "idle_time": 2,
        "average_processing_time": 3.0,
        "value_per_day": 166666.67,
        "utilization_rate": 85.7,
        "created_at": "2025-01-27T10:30:00+08:00",
        "updated_at": "2025-01-27T10:30:00+08:00"
    }
}
```

### 7.5 获取异常分段列表
**GET** `/api/abnormal-segments/`

**查询参数**:
- `page` (可选): 页码，默认1
- `page_size` (可选): 每页数量，默认20
- `scheduling_result_id` (可选): 调度结果ID过滤
- `failure_reason` (可选): 失败原因过滤

**响应示例**:
```json
{
    "success": true,
    "data": {
        "abnormal_segments": [
            {
                "id": 1,
                "segment_id": "SEG999",
                "segment_type": "large",
                "failure_reason": "no_suitable_position",
                "failure_details": "无法找到合适的胎位",
                "segment_length": 20.0,
                "segment_width": 15.0,
                "segment_weight": 500.0,
                "earliest_start": "2025-01-27T10:00:00+08:00",
                "latest_start": "2025-01-30T10:00:00+08:00",
                "created_at": "2025-01-27T10:30:00+08:00"
            }
        ],
        "total": 1,
        "page": 1,
        "page_size": 20,
        "total_pages": 1
    }
}
```

### 7.6 获取调度汇总列表
**GET** `/api/scheduling-summaries/`

**查询参数**:
- `page` (可选): 页码，默认1
- `page_size` (可选): 每页数量，默认20
- `scheduling_result_id` (可选): 调度结果ID过滤

**响应示例**:
```json
{
    "success": true,
    "data": {
        "scheduling_summaries": [
            {
                "id": 1,
                "total_makespan": 30,
                "average_processing_time": 3.5,
                "total_output_value": 2000000,
                "overall_efficiency": 85.5,
                "resource_utilization_rate": 78.3,
                "load_balance_index": 0.82,
                "on_time_completion_rate": 92.1,
                "average_delay_days": 0.8,
                "constraint_violation_count": 3,
                "constraint_satisfaction_rate": 96.5,
                "created_at": "2025-01-27T10:30:00+08:00"
            }
        ],
        "total": 1,
        "page": 1,
        "page_size": 20,
        "total_pages": 1
    }
}
```

### 7.7 获取调度汇总详情
**GET** `/api/scheduling-summaries/{summary_id}/`

**响应示例**:
```json
{
    "success": true,
    "data": {
        "id": 1,
        "scheduling_result": 1,
        "total_makespan": 30,
        "average_processing_time": 3.5,
        "total_output_value": 2000000,
        "overall_efficiency": 85.5,
        "resource_utilization_rate": 78.3,
        "load_balance_index": 0.82,
        "on_time_completion_rate": 92.1,
        "average_delay_days": 0.8,
        "constraint_violation_count": 3,
        "constraint_satisfaction_rate": 96.5,
        "created_at": "2025-01-27T10:30:00+08:00",
        "updated_at": "2025-01-27T10:30:00+08:00"
    }
}
```


```

## 错误响应格式

所有接口的错误响应都遵循以下格式：

```json
{
    "success": false,
    "message": "错误描述信息"
}
```

常见HTTP状态码：
- `200`: 成功
- `201`: 创建成功
- `400`: 请求参数错误
- `404`: 资源不存在
- `500`: 服务器内部错误 