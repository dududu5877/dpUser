# 船舶分段调度系统 API 文档

## 基础信息
- **基础URL**: `http://localhost:8000/api/`
- **认证方式**: 无需认证 (AllowAny)
- **数据格式**: JSON


## 1. DQN算法相关接口

### 1.1 运行DQN调度算法
**POST** `/api/dqn/`

**请求参数**:
```json
{
    "episodes": 3,
    "batch_size": 128,
    "seed": 43,
    "save_interval": 5
}
```

**响应示例**:
```json
{
    "success": true,
    "message": "DQN调度算法执行成功",
    "data": {
        "output": "算法执行输出...",
        "parameters": {
            "episodes": 3,
            "batch_size": 128,
            "seed": 43,
            "save_interval": 5
        }
    }
}
```

### 1.2 获取DQN训练进度
**GET** `/api/dqn/progress/`

**查询参数**:
- `seed` (可选): 随机种子
- `limit` (可选): 返回记录数量，默认100

**响应示例**:
```json
{
    "success": true,
    "data": {
        "training_progress": [
            {
                "episode": 1,
                "total_episodes": 3,
                "seed": 43,
                "segments_count": 872,
                "makespan": "2025-01-27T10:30:00",
                "reward": -0.5,
                "epsilon": 0.9995,
                "std_value": 0.123,
                "monthly_std_segments": 0.456,
                "created_at": "2025-01-27T10:30:00"
            }
        ],
        "total": 1
    }
}
```

### 1.3 获取DQN批量训练结果
**GET** `/api/dqn/batch-results/`

**查询参数**:
- `seed` (可选): 随机种子
- `limit` (可选): 返回记录数量，默认10

**响应示例**:
```json
{
    "success": true,
    "data": {
        "batch_results": [
            {
                "batch_num": 1,
                "seed": 43,
                "segments_count": 872,
                "episodes_completed": 100,
                "makespan_history": [...],
                "reward_history": [...],
                "epsilon_history": [...],
                "std_value_history": [...],
                "std_segments_history": [...],
                "best_makespan_episode": [...],
                "best_std_dev_velue_episode": [...],
                "best_monthly_std_segments_episode": [...],
                "created_at": "2025-01-27T10:30:00"
            }
        ],
        "total": 1
    }
}
```

### 1.4 获取DQN最终训练结果
**GET** `/api/dqn/final-results/`

**查询参数**:
- `seed` (可选): 随机种子
- `limit` (可选): 返回记录数量，默认10

**响应示例**:
```json
{
    "success": true,
    "data": {
        "final_results": [
            {
                "seed": 43,
                "segments_count": 872,
                "episodes": 3,
                "final_makespan": "2025-01-27T10:30:00",
                "final_reward": -0.5,
                "final_epsilon": 0.9995,
                "final_std_value": 0.123,
                "final_monthly_std_segments": 0.456,
                "created_at": "2025-01-27T10:30:00"
            }
        ],
        "total": 1
    }
}
```

### 1.5 获取DQN训练摘要
**GET** `/api/dqn/training-summary/`

**查询参数**:
- `seed` (可选): 随机种子
- `limit` (可选): 返回记录数量，默认10

**响应示例**:
```json
{
    "success": true,
    "data": {
        "training_summary": [
            {
                "summary": {
                    "id": 1,
                    "seed": 43,
                    "segments_count": 872,
                    "episodes": 3,
                    "total_episodes": 3,
                    "created_at": "2025-01-27T10:30:00"
                },
                "details": [
                    {
                        "episode": 1,
                        "makespan": "2025-01-27T10:30:00",
                        "reward": -0.5,
                        "epsilon": 0.9995,
                        "load_balance": 0.123,
                        "std_segments": 0.456
                    }
                ]
            }
        ],
        "total": 1
    }
}
```

## 2. 分段管理接口

### 2.1 获取分段列表
**GET** `/api/segments/`

**查询参数**:
- `page` (可选): 页码，默认1
- `page_size` (可选): 每页数量，默认20
- `ship_number` (可选): 船号过滤
- `block_number` (可选): 分段号过滤

### 2.2 创建分段
**POST** `/api/segments/create/`

**请求体**:
```json
{
    "ship_number": "SHIP001",
    "block_number": "BLOCK001",
    "shape": "平",
    "type": "标准",
    "length": 10.5,
    "width": 8.2,
    "height": 3.0,
    "weight": 150.0,
    "area": 86.1,
    "base_start": "2025-01-01",
    "building_period": 30,
    "earliest_start": "2025-01-01",
    "latest_start": "2025-02-01",
    "output_value": 100000
}
```

### 2.3 获取分段详情
**GET** `/api/segments/{segment_id}/`

### 2.4 更新分段
**PUT** `/api/segments/{segment_id}/update/`

**请求体**: 同创建分段，字段可选

### 2.5 删除分段
**DELETE** `/api/segments/{segment_id}/delete/`

## 3. 胎位管理接口

### 3.1 获取胎位列表
**GET** `/api/mold-positions/`

**查询参数**:
- `page` (可选): 页码，默认1
- `page_size` (可选): 每页数量，默认20
- `position_ID` (可选): 胎位ID过滤
- `labor_team` (可选): 班组过滤

### 3.2 创建胎位
**POST** `/api/mold-positions/create/`

**请求体**:
```json
{
    "position_ID": "POS001",
    "length": 12.0,
    "width": 10.0,
    "height": 4.0,
    "area": 120.0,
    "load_capacity": 200.0,
    "placement_type": "平",
    "labor_team": "班组A",
    "efficiency": 0.95
}
```

### 3.3 获取胎位详情
**GET** `/api/mold-positions/{position_id}/`

### 3.4 更新胎位
**PUT** `/api/mold-positions/{position_id}/update/`

**请求体**: 同创建胎位，字段可选

### 3.5 删除胎位
**DELETE** `/api/mold-positions/{position_id}/delete/`

## 4. 调度结果管理接口

### 4.1 获取调度历史
**GET** `/api/schedule/history/`

**查询参数**:
- `page` (可选): 页码，默认1
- `page_size` (可选): 每页数量，默认20
- `status` (可选): 状态过滤
- `algorithm_type` (可选): 算法类型过滤

### 4.2 获取调度详情
**GET** `/api/schedule/{schedule_id}/`

### 4.3 下载调度结果
**GET** `/api/schedule/{schedule_id}/download/`

## 5. 文件管理接口

### 5.1 上传文件到数据导入目录
**POST** `/api/upload/`

**功能说明**: 上传Excel文件到`数据导入/`目录，支持文件类型验证和重名处理

**请求参数**:
- `file`: Excel文件 (.xlsx 或 .xls)
- `file_type`: 文件类型 (mold/segment/init_position/other)

**请求示例**:
```bash
curl -X POST http://localhost:8000/api/upload/ \
  -F "file=@分段信息表.xlsx" \
  -F "file_type=segment"
```

**响应示例**:
```json
{
    "success": true,
    "message": "文件上传成功",
    "data": {
        "file": {
            "id": 1,
            "name": "分段信息表.xlsx",
            "original_name": "分段信息表.xlsx",
            "file_type": "segment",
            "file_size": 15360,
            "file_path": "taiweifenduansuanfa/数据导入/1703123456_分段信息表.xlsx",
            "is_processed": false,
            "processing_status": "pending",
            "uploaded_at": "2025-01-27T10:30:00"
        },
        "process_result": "文件处理结果...",
        "file_path": "taiweifenduansuanfa/数据导入/1703123456_分段信息表.xlsx"
    }
}
```

**特性**:
- 自动验证文件格式（仅支持.xlsx和.xls）
- 自动生成唯一文件名（时间戳前缀）
- 文件保存到`taiweifenduansuanfa/数据导入/`目录
- 支持文件类型分类管理
- 自动创建目录（如果不存在）

**错误响应**:
```json
{
    "success": false,
    "message": "只支持Excel文件格式(.xlsx, .xls)"
}
```

### 5.2 获取文件列表
**GET** `/api/files/`

**查询参数**:
- `page` (可选): 页码，默认1
- `page_size` (可选): 每页数量，默认20
- `file_type` (可选): 文件类型过滤

### 5.3 Excel文件导入数据库
**POST** `/api/import-excel/`

**功能说明**: 使用`import_excel_to_mysql.py`将Excel文件直接导入MySQL数据库

**请求参数**:
- `file`: Excel文件 (.xlsx 或 .xls)
- `file_type`: 文件类型 (mold/segment/init_position)

**请求示例**:
```bash
curl -X POST http://localhost:8000/api/import-excel/ \
  -F "file=@分段信息表.xlsx" \
  -F "file_type=segment"
```

**响应示例**:
```json
{
    "success": true,
    "message": "Excel文件导入数据库成功",
    "data": {
        "file": {
            "id": 1,
            "name": "分段信息表.xlsx",
            "file_type": "segment",
            "file_path": "taiweifenduansuanfa/数据导入/1703123456_分段信息表.xlsx",
            "is_processed": true,
            "processing_status": "completed"
        },
        "import_result": {
            "success": true,
            "message": "分段信息导入成功",
            "import_method": "import_excel_to_mysql"
        },
        "file_path": "taiweifenduansuanfa/数据导入/1703123456_分段信息表.xlsx"
    }
}
```

**特性**:
- 直接导入MySQL数据库，无需中间处理
- 支持分段信息、胎位信息、初始胎位信息三种类型
- 自动数据验证和清洗
- 批量导入优化，性能更好
- 完整的错误处理和状态跟踪

### 5.4 获取数据库导入状态
**GET** `/api/import-status/`

**查询参数**:
- `page` (可选): 页码，默认1
- `page_size` (可选): 每页数量，默认20
- `file_type` (可选): 文件类型过滤
- `status` (可选): 处理状态过滤 (pending/processing/completed/failed)

**响应示例**:
```json
{
    "success": true,
    "data": {
        "files": [...],
        "total": 10,
        "page": 1,
        "page_size": 20,
        "total_pages": 1,
        "statistics": {
            "total_files": 10,
            "processed_files": 8,
            "failed_files": 1,
            "pending_files": 1
        }
    }
}
```

## 6. 统计信息接口

### 6.1 获取统计信息
**GET** `/api/statistics/`

## Postman 测试集合

### 1. 运行DQN算法测试
```
POST http://localhost:8000/api/dqn/
Content-Type: application/json

{
    "episodes": 3,
    "batch_size": 128,
    "seed": 43,
    "save_interval": 5
}
```

### 2. 查询DQN训练进度测试
```
GET http://localhost:8000/api/dqn/progress/?seed=43&limit=10
```

### 3. 创建分段测试
```
POST http://localhost:8000/api/segments/create/
Content-Type: application/json

{
    "ship_number": "SHIP001",
    "block_number": "BLOCK001",
    "shape": "平",
    "type": "标准",
    "length": 10.5,
    "width": 8.2,
    "height": 3.0,
    "weight": 150.0,
    "area": 86.1,
    "base_start": "2025-01-01",
    "building_period": 30,
    "earliest_start": "2025-01-01",
    "latest_start": "2025-02-01",
    "output_value": 100000
}
```

### 4. 查询分段列表测试
```
GET http://localhost:8000/api/segments/?page=1&page_size=10
```

### 5. 创建胎位测试
```
POST http://localhost:8000/api/mold-positions/create/
Content-Type: application/json

{
    "position_ID": "POS001",
    "length": 12.0,
    "width": 10.0,
    "height": 4.0,
    "area": 120.0,
    "load_capacity": 200.0,
    "placement_type": "平",
    "labor_team": "班组A",
    "efficiency": 0.95
}
```

### 6. 查询胎位列表测试
```
GET http://localhost:8000/api/mold-positions/?page=1&page_size=10
```

### 7. 上传Excel文件到数据导入目录测试
```
POST http://localhost:8000/api/upload/
Content-Type: multipart/form-data

Form Data:
- file: [选择Excel文件]
- file_type: segment
```

**使用Postman测试**:
1. 选择POST方法
2. 输入URL: `http://localhost:8000/api/upload/`
3. 在Body中选择form-data
4. 添加key: `file` (类型选择File)，选择Excel文件
5. 添加key: `file_type` (类型选择Text)，输入: `segment`
6. 发送请求

**预期响应**:
```json
{
    "success": true,
    "message": "文件上传成功",
    "data": {
        "file": {
            "id": 1,
            "name": "分段信息表.xlsx",
            "file_type": "segment",
            "file_path": "taiweifenduansuanfa/数据导入/1703123456_分段信息表.xlsx"
        },
        "file_path": "taiweifenduansuanfa/数据导入/1703123456_分段信息表.xlsx"
    }
}
```

### 8. Excel文件导入数据库测试
```
POST http://localhost:8000/api/import-excel/
Content-Type: multipart/form-data

Form Data:
- file: [选择Excel文件]
- file_type: segment
```

**使用Postman测试**:
1. 选择POST方法
2. 输入URL: `http://localhost:8000/api/import-excel/`
3. 在Body中选择form-data
4. 添加key: `file` (类型选择File)，选择Excel文件
5. 添加key: `file_type` (类型选择Text)，输入: `segment`
6. 发送请求

**预期响应**:
```json
{
    "success": true,
    "message": "Excel文件导入数据库成功",
    "data": {
        "file": {
            "id": 1,
            "name": "分段信息表.xlsx",
            "file_type": "segment",
            "is_processed": true,
            "processing_status": "completed"
        },
        "import_result": {
            "success": true,
            "message": "分段信息导入成功",
            "import_method": "import_excel_to_mysql"
        }
    }
}
```

### 9. 查询数据库导入状态测试
```
GET http://localhost:8000/api/import-status/?file_type=segment&status=completed
```

**预期响应**:
```json
{
    "success": true,
    "data": {
        "files": [...],
        "statistics": {
            "total_files": 5,
            "processed_files": 3,
            "failed_files": 1,
            "pending_files": 1
        }
    }
}
```

## 7. 调度详情管理接口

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

### 7.8 根据调度结果ID获取完整调度详情
**GET** `/api/scheduling-details/{scheduling_result_id}/`

**响应示例**:
```json
{
    "success": true,
    "data": {
        "segment_scheduling_details": [...],
        "abnormal_segments": [...],
        "mold_position_utilizations": [...],
        "scheduling_summary": {...},
        "statistics": {
            "total_segments": 100,
            "abnormal_segments": 3,
            "total_positions": 25,
            "has_summary": true
        }
    }
}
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