# 分段胎位调度系统数据库结构

## 数据库概述

数据库名称：`segment_scheduling_db`  
字符集：`utf8mb4`  
排序规则：`utf8mb4_unicode_ci`

## 表结构总览

| 表名 | 中文名称 | 记录数 | 主要功能 |
|------|----------|--------|----------|
| `segments` | 分段信息表 | 动态 | 存储分段基本信息、尺寸、时间等 |
| `mold_positions` | 胎位信息表 | 动态 | 存储胎位基本信息、能力、状态等 |
| `scheduling_results` | 调度结果表 | 动态 | 存储调度任务和结果信息 |
| `uploaded_files` | 上传文件表 | 动态 | 存储上传的Excel文件信息 |
| `dqn_training_progress` | DQN训练进度表 | 动态 | 存储DQN训练过程中的进度数据 |
| `dqn_batch_results` | DQN批量训练结果表 | 动态 | 存储DQN批量训练的汇总结果 |
| `dqn_training_summary` | DQN训练摘要表 | 动态 | 存储DQN训练的摘要信息 |
| `dqn_training_details` | DQN训练详细数据表 | 动态 | 存储DQN训练的详细数据 |
| `dqn_final_results` | DQN最终结果表 | 动态 | 存储DQN训练的最终结果 |
| `dqn_model_files` | DQN模型文件表 | 动态 | 存储DQN模型文件信息 |
| `segment_scheduling_details` | 分段调度详情表 | 动态 | 存储分段调度的详细信息 |
| `abnormal_segments` | 异常分段表 | 动态 | 存储无法调度的异常分段信息 |
| `mold_position_utilizations` | 胎位利用率表 | 动态 | 存储胎位利用率统计信息 |
| `scheduling_summaries` | 调度汇总表 | 动态 | 存储调度结果的汇总统计信息 |

## 详细表结构

### 1. segments (分段信息表)

**表描述**: 存储船舶分段的基本信息、尺寸规格、时间安排和调度状态

| 字段名 | 数据类型 | 长度 | 是否为空 | 默认值 | 说明 |
|--------|----------|------|----------|--------|------|
| `id` | INT | - | NOT NULL | AUTO_INCREMENT | 主键，自增ID |
| `ship_number` | VARCHAR | 50 | NOT NULL | - | 船号 |
| `block_number` | VARCHAR | 50 | NOT NULL | - | 分段号 |
| `shape` | VARCHAR | 20 | NOT NULL | - | 分段类型（平直/曲面） |
| `type` | VARCHAR | 20 | NOT NULL | - | 分段类型（定置/通用） |
| `length` | FLOAT | - | NOT NULL | 0 | 长度 |
| `width` | FLOAT | - | NOT NULL | 0 | 宽度 |
| `height` | FLOAT | - | NOT NULL | 0 | 高度 |
| `weight` | FLOAT | - | NOT NULL | 0 | 重量 |
| `area` | FLOAT | - | NOT NULL | 0 | 投影面积 |
| `base_start` | DATETIME | - | NOT NULL | - | 上胎基准日期 |
| `building_period` | INT | - | NOT NULL | 0 | 建造周期(天) |
| `earliest_start` | DATETIME | - | NOT NULL | - | 最早开工时间 |
| `latest_start` | DATETIME | - | NOT NULL | - | 最晚开工时间 |
| `scheduled_start` | DATETIME | - | NULL | NULL | 实际上胎时间 |
| `scheduled_finish` | DATETIME | - | NULL | NULL | 实际下胎时间 |
| `mold_position_id` | INT | - | NULL | NULL | 分配的胎位ID（外键） |
| `output_value` | FLOAT | - | NOT NULL | 0 | 分段产出值 |
| `is_combined` | BOOLEAN | - | NOT NULL | FALSE | 是否组合分段 |
| `combined_segments` | VARCHAR | 200 | NULL | NULL | 组合分段 |
| `paired_segment` | VARCHAR | 200 | NULL | NULL | 成对分段 |
| `placement_type` | VARCHAR | 20 | NULL | NULL | 可放置分段类型 |
| `arranged` | BOOLEAN | - | NOT NULL | FALSE | 是否已安排 |
| `created_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |
| `updated_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 更新时间 |

**索引**:
- PRIMARY KEY (`id`)
- INDEX `idx_ship_block` (`ship_number`, `block_number`)
- INDEX `idx_base_start` (`base_start`)
- INDEX `idx_arranged` (`arranged`)
- FOREIGN KEY (`mold_position_id`) REFERENCES `mold_positions`(`id`)

**计算字段**:
- `delay`: 延期天数 = `scheduled_start` - `latest_start`
- `is_fixed`: 是否为定置分段（110或111）

---

### 2. mold_positions (胎位信息表)

**表描述**: 存储胎位的基本信息、尺寸规格、能力参数和当前状态

| 字段名 | 数据类型 | 长度 | 是否为空 | 默认值 | 说明 |
|--------|----------|------|----------|--------|------|
| `id` | INT | - | NOT NULL | AUTO_INCREMENT | 主键，自增ID |
| `first_level_area` | VARCHAR | 100 | NOT NULL | - | 一级区域 |
| `second_level_area` | VARCHAR | 100 | NOT NULL | - | 二级区域 |
| `position_ID` | VARCHAR | 50 | NOT NULL | - | 胎位编号 |
| `description` | VARCHAR | 200 | NOT NULL | - | 胎位描述 |
| `length` | FLOAT | - | NOT NULL | 0 | 长度 |
| `width` | FLOAT | - | NOT NULL | 0 | 宽度 |
| `height` | FLOAT | - | NOT NULL | 0 | 高度限制 |
| `area` | FLOAT | - | NOT NULL | 0 | 投影面积 |
| `load_capacity` | FLOAT | - | NOT NULL | 0 | 起重能力(T) |
| `labor_team` | VARCHAR | 50 | NOT NULL | - | 劳务队 |
| `type` | VARCHAR | 20 | NOT NULL | - | 胎位类型（定置/通用） |
| `placement_type` | VARCHAR | 20 | NOT NULL | '通用' | 可放置分段类型 |
| `designated_segment` | VARCHAR | 50 | NULL | NULL | 指定分段编号 |
| `occupied` | BOOLEAN | - | NOT NULL | FALSE | 是否被占用 |
| `current_segment` | VARCHAR | 50 | NULL | NULL | 当前占用分段 |
| `last_finish_time` | DATETIME | - | NULL | NULL | 最后计划脱胎日期 |
| `record` | JSON | - | NOT NULL | '[]' | 已在该胎位的分段记录 |
| `left_area` | JSON | - | NOT NULL | '{}' | 剩余空间记录 |
| `created_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |
| `updated_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 更新时间 |

**索引**:
- PRIMARY KEY (`id`)
- UNIQUE KEY `uk_position_id` (`position_ID`)
- INDEX `idx_area` (`first_level_area`, `second_level_area`)
- INDEX `idx_labor_team` (`labor_team`)
- INDEX `idx_occupied` (`occupied`)

**计算字段**:
- `is_mobile`: 是否为机动胎位（劳务队="机动"）

---

### 3. scheduling_results (调度结果表)

**表描述**: 存储调度任务的基本信息、参数配置、执行结果和状态

| 字段名 | 数据类型 | 长度 | 是否为空 | 默认值 | 说明 |
|--------|----------|------|----------|--------|------|
| `id` | INT | - | NOT NULL | AUTO_INCREMENT | 主键，自增ID |
| `name` | VARCHAR | 200 | NOT NULL | - | 调度任务名称 |
| `description` | TEXT | - | NULL | - | 任务描述 |
| `mold_file_id` | INT | - | NOT NULL | - | 胎位信息文件ID（外键） |
| `segment_file_id` | INT | - | NOT NULL | - | 分段信息文件ID（外键） |
| `init_position_file_id` | INT | - | NULL | NULL | 初始胎位信息文件ID（外键） |
| `algorithm_type` | VARCHAR | 50 | NOT NULL | 'SchedulingSystem' | 算法类型 |
| `rule` | VARCHAR | 100 | NOT NULL | 'responses_area_position and least_area_position' | 调度规则 |
| `total_segments` | INT | - | NOT NULL | 0 | 总分段数 |
| `scheduled_segments` | INT | - | NOT NULL | 0 | 已调度分段数 |
| `abnormal_segments` | INT | - | NOT NULL | 0 | 异常分段数 |
| `max_makespan` | INT | - | NOT NULL | 0 | 最大完工时间 |
| `max_finish_time` | DATETIME | - | NULL | NULL | 最晚完工时间 |
| `result_file` | VARCHAR | 255 | NULL | NULL | 结果文件路径 |
| `result_file_path` | VARCHAR | 500 | NULL | NULL | 结果文件完整路径 |
| `status` | VARCHAR | 20 | NOT NULL | 'pending' | 状态（pending/processing/completed/failed） |
| `error_message` | TEXT | - | NULL | - | 错误信息 |
| `started_at` | DATETIME | - | NULL | NULL | 开始时间 |
| `completed_at` | DATETIME | - | NULL | NULL | 完成时间 |
| `created_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |
| `updated_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 更新时间 |

**索引**:
- PRIMARY KEY (`id`)
- INDEX `idx_status` (`status`)
- INDEX `idx_algorithm_type` (`algorithm_type`)
- INDEX `idx_created_at` (`created_at`)
- FOREIGN KEY (`mold_file_id`) REFERENCES `uploaded_files`(`id`)
- FOREIGN KEY (`segment_file_id`) REFERENCES `uploaded_files`(`id`)
- FOREIGN KEY (`init_position_file_id`) REFERENCES `uploaded_files`(`id`)

**计算字段**:
- `processing_time`: 处理时间 = `completed_at` - `started_at`

---

### 4. uploaded_files (上传文件表)

**表描述**: 存储用户上传的Excel文件信息、处理状态和统计结果

| 字段名 | 数据类型 | 长度 | 是否为空 | 默认值 | 说明 |
|--------|----------|------|----------|--------|------|
| `id` | INT | - | NOT NULL | AUTO_INCREMENT | 主键，自增ID |
| `name` | VARCHAR | 200 | NOT NULL | - | 文件名 |
| `original_name` | VARCHAR | 200 | NOT NULL | - | 原始文件名 |
| `file_type` | VARCHAR | 20 | NOT NULL | - | 文件类型（mold/segment/init_position/other） |
| `file` | VARCHAR | 255 | NOT NULL | - | 文件存储路径 |
| `file_size` | BIGINT | - | NOT NULL | 0 | 文件大小(字节) |
| `file_path` | VARCHAR | 500 | NOT NULL | - | 文件完整路径 |
| `is_processed` | BOOLEAN | - | NOT NULL | FALSE | 是否已处理 |
| `processing_status` | VARCHAR | 20 | NOT NULL | 'pending' | 处理状态（pending/processing/completed/failed） |
| `error_message` | TEXT | - | NULL | - | 错误信息 |
| `total_records` | INT | - | NOT NULL | 0 | 总记录数 |
| `valid_records` | INT | - | NOT NULL | 0 | 有效记录数 |
| `invalid_records` | INT | - | NOT NULL | 0 | 无效记录数 |
| `uploaded_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 上传时间 |
| `processed_at` | DATETIME | - | NULL | NULL | 处理时间 |
| `updated_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 更新时间 |

**索引**:
- PRIMARY KEY (`id`)
- INDEX `idx_file_type` (`file_type`)
- INDEX `idx_processing_status` (`processing_status`)
- INDEX `idx_uploaded_at` (`uploaded_at`)

**计算字段**:
- `file_size_mb`: 文件大小(MB) = `file_size` / (1024 * 1024)
- `file_extension`: 文件扩展名

---

### 5. dqn_training_progress (DQN训练进度表)

**表描述**: 存储DQN训练过程中的实时进度数据

| 字段名 | 数据类型 | 长度 | 是否为空 | 默认值 | 说明 |
|--------|----------|------|----------|--------|------|
| `id` | INT | - | NOT NULL | AUTO_INCREMENT | 主键，自增ID |
| `episode` | INT | - | NOT NULL | - | 当前训练轮次 |
| `total_episodes` | INT | - | NOT NULL | - | 总训练轮次 |
| `seed` | INT | - | NOT NULL | - | 随机种子 |
| `segments_count` | INT | - | NOT NULL | - | 分段数量 |
| `makespan` | DATETIME | - | NULL | NULL | 最大完工时间 |
| `reward` | DECIMAL | 10,4 | NULL | NULL | 奖励值 |
| `epsilon` | DECIMAL | 10,6 | NULL | NULL | 探索率 |
| `std_value` | DECIMAL | 10,4 | NULL | NULL | 标准差 |
| `monthly_std_segments` | DECIMAL | 10,4 | NULL | NULL | 月度分段标准差 |
| `created_at` | TIMESTAMP | - | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |

**索引**:
- PRIMARY KEY (`id`)
- INDEX `idx_seed_episode` (`seed`, `episode`)
- INDEX `idx_created_at` (`created_at`)

---

### 6. dqn_batch_results (DQN批量训练结果表)

**表描述**: 存储DQN批量训练的汇总结果数据

| 字段名 | 数据类型 | 长度 | 是否为空 | 默认值 | 说明 |
|--------|----------|------|----------|--------|------|
| `id` | INT | - | NOT NULL | AUTO_INCREMENT | 主键，自增ID |
| `batch_num` | INT | - | NOT NULL | - | 批次编号 |
| `seed` | INT | - | NOT NULL | - | 随机种子 |
| `segments_count` | INT | - | NOT NULL | - | 分段数量 |
| `episodes_completed` | INT | - | NOT NULL | - | 已完成的训练轮次 |
| `makespan_history` | JSON | - | NULL | NULL | 完工时间历史 |
| `reward_history` | JSON | - | NULL | NULL | 奖励历史 |
| `epsilon_history` | JSON | - | NULL | NULL | 探索率历史 |
| `std_value_history` | JSON | - | NULL | NULL | 标准差历史 |
| `std_segments_history` | JSON | - | NULL | NULL | 分段标准差历史 |
| `best_makespan_episode` | JSON | - | NULL | NULL | 最佳完工时间轮次 |
| `best_std_dev_velue_episode` | JSON | - | NULL | NULL | 最佳标准差轮次 |
| `best_monthly_std_segments_episode` | JSON | - | NULL | NULL | 最佳月度标准差轮次 |
| `created_at` | TIMESTAMP | - | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |

**索引**:
- PRIMARY KEY (`id`)
- INDEX `idx_seed_batch` (`seed`, `batch_num`)
- INDEX `idx_created_at` (`created_at`)

---

### 7. dqn_training_summary (DQN训练摘要表)

**表描述**: 存储DQN训练的摘要信息

| 字段名 | 数据类型 | 长度 | 是否为空 | 默认值 | 说明 |
|--------|----------|------|----------|--------|------|
| `id` | INT | - | NOT NULL | AUTO_INCREMENT | 主键，自增ID |
| `seed` | INT | - | NOT NULL | - | 随机种子 |
| `segments_count` | INT | - | NOT NULL | - | 分段数量 |
| `episodes` | INT | - | NOT NULL | - | 训练轮次 |
| `total_episodes` | INT | - | NOT NULL | - | 总轮次 |
| `created_at` | TIMESTAMP | - | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |

**索引**:
- PRIMARY KEY (`id`)
- INDEX `idx_seed` (`seed`)
- INDEX `idx_created_at` (`created_at`)

---

### 8. dqn_training_details (DQN训练详细数据表)

**表描述**: 存储DQN训练的详细数据

| 字段名 | 数据类型 | 长度 | 是否为空 | 默认值 | 说明 |
|--------|----------|------|----------|--------|------|
| `id` | INT | - | NOT NULL | AUTO_INCREMENT | 主键，自增ID |
| `summary_id` | INT | - | NOT NULL | - | 训练摘要ID（外键） |
| `episode` | INT | - | NOT NULL | - | 训练轮次 |
| `makespan` | DATETIME | - | NULL | NULL | 完工时间 |
| `reward` | DECIMAL | 10,4 | NULL | NULL | 奖励值 |
| `epsilon` | DECIMAL | 10,6 | NULL | NULL | 探索率 |
| `load_balance` | DECIMAL | 10,4 | NULL | NULL | 负载均衡度 |
| `std_segments` | DECIMAL | 10,4 | NULL | NULL | 分段标准差 |
| `created_at` | TIMESTAMP | - | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |

**索引**:
- PRIMARY KEY (`id`)
- FOREIGN KEY (`summary_id`) REFERENCES `dqn_training_summary`(`id`) ON DELETE CASCADE
- INDEX `idx_summary_episode` (`summary_id`, `episode`)
- INDEX `idx_created_at` (`created_at`)

---

### 9. dqn_final_results (DQN最终结果表)

**表描述**: 存储DQN训练的最终结果

| 字段名 | 数据类型 | 长度 | 是否为空 | 默认值 | 说明 |
|--------|----------|------|----------|--------|------|
| `id` | INT | - | NOT NULL | AUTO_INCREMENT | 主键，自增ID |
| `seed` | INT | - | NOT NULL | - | 随机种子 |
| `segments_count` | INT | - | NOT NULL | - | 分段数量 |
| `episodes` | INT | - | NOT NULL | - | 训练轮次 |
| `final_makespan` | DATETIME | - | NULL | NULL | 最终完工时间 |
| `final_reward` | DECIMAL | 10,4 | NULL | NULL | 最终奖励值 |
| `final_epsilon` | DECIMAL | 10,6 | NULL | NULL | 最终探索率 |
| `final_std_value` | DECIMAL | 10,4 | NULL | NULL | 最终标准差 |
| `final_monthly_std_segments` | DECIMAL | 10,4 | NULL | NULL | 最终月度分段标准差 |
| `created_at` | TIMESTAMP | - | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |

**索引**:
- PRIMARY KEY (`id`)
- INDEX `idx_seed` (`seed`)
- INDEX `idx_created_at` (`created_at`)

---

### 10. dqn_model_files (DQN模型文件表)

**表描述**: 存储DQN模型文件信息

| 字段名 | 数据类型 | 长度 | 是否为空 | 默认值 | 说明 |
|--------|----------|------|----------|--------|------|
| `id` | INT | - | NOT NULL | AUTO_INCREMENT | 主键，自增ID |
| `seed` | INT | - | NOT NULL | - | 随机种子 |
| `segments_count` | INT | - | NOT NULL | - | 分段数量 |
| `episode` | INT | - | NOT NULL | - | 训练轮次 |
| `model_path` | VARCHAR | 500 | NOT NULL | - | 模型文件路径 |
| `model_size` | BIGINT | - | NULL | NULL | 模型文件大小(字节) |
| `created_at` | TIMESTAMP | - | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |

**索引**:
- PRIMARY KEY (`id`)
- INDEX `idx_seed_episode` (`seed`, `episode`)
- INDEX `idx_created_at` (`created_at`)

---

## 表关系图

```
uploaded_files (上传文件表)
    ↑
    | (1:N)
    ↓
scheduling_results (调度结果表)
    ↑
    | (1:N)
    ↓
segments (分段信息表) ←→ mold_positions (胎位信息表)

dqn_training_summary (DQN训练摘要表)
    ↑
    | (1:N)
    ↓
dqn_training_details (DQN训练详细数据表)

dqn_training_progress (DQN训练进度表)
dqn_batch_results (DQN批量训练结果表)
dqn_final_results (DQN最终结果表)
dqn_model_files (DQN模型文件表)

# 新增的调度详情表
scheduling_results (调度结果表)
    ↑
    | (1:N)
    ↓
segment_scheduling_details (分段调度详情表)
abnormal_segments (异常分段表)
mold_position_utilizations (胎位利用率表)
scheduling_summaries (调度汇总表)
```

**关系说明**:
1. `uploaded_files` → `scheduling_results`: 一个文件可以用于多个调度任务
2. `scheduling_results` → `segments`: 一个调度任务包含多个分段
3. `segments` → `mold_positions`: 分段可以分配到胎位（多对一）
4. `dqn_training_summary` → `dqn_training_details`: 一个训练摘要包含多个详细数据记录
5. DQN相关表之间通过`seed`和`episode`字段关联
6. `scheduling_results` → `segment_scheduling_details`: 一个调度结果包含多个分段调度详情
7. `scheduling_results` → `abnormal_segments`: 一个调度结果包含多个异常分段记录
8. `scheduling_results` → `mold_position_utilizations`: 一个调度结果包含多个胎位利用率记录
9. `scheduling_results` → `scheduling_summaries`: 一个调度结果包含一个调度汇总记录

## 数据字典

### 状态枚举值

**scheduling_results.status**:
- `pending`: 待处理
- `processing`: 处理中
- `completed`: 已完成
- `failed`: 失败

**uploaded_files.processing_status**:
- `pending`: 待处理
- `processing`: 处理中
- `completed`: 已完成
- `failed`: 失败

**uploaded_files.file_type**:
- `mold`: 胎位信息
- `segment`: 分段信息
- `init_position`: 初始胎位信息
- `other`: 其他

### 字段约束

1. **非空约束**: 所有主键和关键业务字段都设置了NOT NULL约束
2. **外键约束**: 建立了完整的外键关系，确保数据完整性
3. **默认值**: 为数值型字段设置了合理的默认值
4. **字符集**: 所有文本字段使用UTF-8编码，支持中文
5. **JSON字段**: DQN相关表使用JSON字段存储复杂数据结构

## 视图定义

### 1. dqn_training_stats (DQN训练统计视图)
```sql
CREATE OR REPLACE VIEW dqn_training_stats AS
SELECT 
    seed,
    segments_count,
    COUNT(*) as total_training_sessions,
    AVG(episodes) as avg_episodes,
    MIN(created_at) as first_training,
    MAX(created_at) as last_training,
    AVG(final_reward) as avg_final_reward,
    AVG(final_std_value) as avg_final_std_value
FROM dqn_final_results
GROUP BY seed, segments_count;
```

### 2. dqn_progress_view (DQN训练进度视图)
```sql
CREATE OR REPLACE VIEW dqn_progress_view AS
SELECT 
    seed,
    segments_count,
    episode,
    total_episodes,
    makespan,
    reward,
    epsilon,
    std_value,
    monthly_std_segments,
    created_at,
    ROUND((episode / total_episodes) * 100, 2) as progress_percentage
FROM dqn_training_progress
ORDER BY seed, segments_count, episode;
```

## 性能优化建议

1. **索引优化**: 为常用查询字段建立了索引
2. **分区策略**: 对于大数据量，可考虑按时间分区
3. **归档策略**: 历史数据可考虑归档到历史表
4. **缓存策略**: 热点数据可考虑使用Redis缓存
5. **DQN数据优化**: DQN训练数据量大，建议定期清理历史数据

## 数据维护

1. **备份策略**: 建议每日备份数据库
2. **清理策略**: 定期清理过期的文件记录和DQN训练数据
3. **监控策略**: 监控表大小和查询性能
4. **维护策略**: 定期优化表和索引
5. **DQN数据管理**: 定期清理过期的训练进度和模型文件
6. **调度详情数据管理**: 定期清理过期的调度详情数据，保持数据库性能

## 新增表结构

### 11. segment_scheduling_details (分段调度详情表)

**表描述**: 存储分段调度的详细信息，包括时间安排、胎位分配、延期情况等

| 字段名 | 数据类型 | 长度 | 是否为空 | 默认值 | 说明 |
|--------|----------|------|----------|--------|------|
| `id` | INT | - | NOT NULL | AUTO_INCREMENT | 主键，自增ID |
| `scheduling_result` | INT | - | NOT NULL | - | 调度结果ID（外键） |
| `segment_id` | VARCHAR | 100 | NOT NULL | - | 分段编号 |
| `segment_type` | VARCHAR | 20 | NOT NULL | 'normal' | 分段类型（normal/combined） |
| `mold_position_id` | VARCHAR | 100 | NOT NULL | - | 分配的胎位ID |
| `mold_position_description` | VARCHAR | 200 | NOT NULL | - | 胎位描述 |
| `scheduled_start_time` | DATETIME | - | NULL | NULL | 计划开始时间 |
| `scheduled_finish_time` | DATETIME | - | NULL | NULL | 计划完成时间 |
| `delay_days` | INT | - | NOT NULL | 0 | 延期天数 |
| `is_on_time` | BOOLEAN | - | NOT NULL | TRUE | 是否按时 |
| `segment_length` | FLOAT | - | NULL | NULL | 分段长度 |
| `segment_width` | FLOAT | - | NULL | NULL | 分段宽度 |
| `segment_weight` | FLOAT | - | NULL | NULL | 分段重量 |
| `building_period` | INT | - | NULL | NULL | 建造周期 |
| `output_value` | FLOAT | - | NULL | NULL | 产出值 |
| `sub_segments` | JSON | - | NULL | NULL | 子分段信息（组合分段） |
| `created_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |
| `updated_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 更新时间 |

**索引**:
- PRIMARY KEY (`id`)
- INDEX `idx_scheduling_result` (`scheduling_result`)
- INDEX `idx_segment_id` (`segment_id`)
- INDEX `idx_mold_position_id` (`mold_position_id`)
- INDEX `idx_scheduled_start_time` (`scheduled_start_time`)
- FOREIGN KEY (`scheduling_result`) REFERENCES `scheduling_results`(`id`) ON DELETE CASCADE

---

### 12. abnormal_segments (异常分段表)

**表描述**: 存储无法调度的异常分段信息，包括失败原因和约束信息

| 字段名 | 数据类型 | 长度 | 是否为空 | 默认值 | 说明 |
|--------|----------|------|----------|--------|------|
| `id` | INT | - | NOT NULL | AUTO_INCREMENT | 主键，自增ID |
| `scheduling_result` | INT | - | NOT NULL | - | 调度结果ID（外键） |
| `segment_id` | VARCHAR | 100 | NOT NULL | - | 分段编号 |
| `segment_type` | VARCHAR | 20 | NOT NULL | - | 分段类型 |
| `failure_reason` | VARCHAR | 100 | NOT NULL | - | 失败原因 |
| `failure_details` | TEXT | - | NULL | - | 失败详情 |
| `segment_length` | FLOAT | - | NULL | NULL | 分段长度 |
| `segment_width` | FLOAT | - | NULL | NULL | 分段宽度 |
| `segment_weight` | FLOAT | - | NULL | NULL | 分段重量 |
| `earliest_start` | DATETIME | - | NULL | NULL | 最早开始时间 |
| `latest_start` | DATETIME | - | NULL | NULL | 最晚开始时间 |
| `created_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |
| `updated_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 更新时间 |

**索引**:
- PRIMARY KEY (`id`)
- INDEX `idx_scheduling_result` (`scheduling_result`)
- INDEX `idx_segment_id` (`segment_id`)
- INDEX `idx_failure_reason` (`failure_reason`)
- FOREIGN KEY (`scheduling_result`) REFERENCES `scheduling_results`(`id`) ON DELETE CASCADE

---

### 13. mold_position_utilizations (胎位利用率表)

**表描述**: 存储胎位利用率统计信息，包括分配分段数、处理时间、产出值等

| 字段名 | 数据类型 | 长度 | 是否为空 | 默认值 | 说明 |
|--------|----------|------|----------|--------|------|
| `id` | INT | - | NOT NULL | AUTO_INCREMENT | 主键，自增ID |
| `scheduling_result` | INT | - | NOT NULL | - | 调度结果ID（外键） |
| `mold_position_id` | VARCHAR | 100 | NOT NULL | - | 胎位ID |
| `mold_position_description` | VARCHAR | 200 | NOT NULL | - | 胎位描述 |
| `total_segments_assigned` | INT | - | NOT NULL | 0 | 分配的分段总数 |
| `total_processing_time` | INT | - | NOT NULL | 0 | 总处理时间（天） |
| `total_output_value` | FLOAT | - | NOT NULL | 0.0 | 总产出值 |
| `first_start_time` | DATETIME | - | NULL | NULL | 第一个分段开始时间 |
| `last_finish_time` | DATETIME | - | NULL | NULL | 最后一个分段完成时间 |
| `idle_time` | INT | - | NOT NULL | 0 | 空闲时间（天） |
| `average_processing_time` | FLOAT | - | NOT NULL | 0.0 | 平均处理时间 |
| `value_per_day` | FLOAT | - | NOT NULL | 0.0 | 日均产出值 |
| `utilization_rate` | FLOAT | - | NOT NULL | 0.0 | 利用率百分比 |
| `created_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |
| `updated_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 更新时间 |

**索引**:
- PRIMARY KEY (`id`)
- INDEX `idx_scheduling_result` (`scheduling_result`)
- INDEX `idx_mold_position_id` (`mold_position_id`)
- INDEX `idx_utilization_rate` (`utilization_rate`)
- FOREIGN KEY (`scheduling_result`) REFERENCES `scheduling_results`(`id`) ON DELETE CASCADE

---

### 14. scheduling_summaries (调度汇总表)

**表描述**: 存储调度结果的汇总统计信息，包括整体效率、负载均衡等指标

| 字段名 | 数据类型 | 长度 | 是否为空 | 默认值 | 说明 |
|--------|----------|------|----------|--------|------|
| `id` | INT | - | NOT NULL | AUTO_INCREMENT | 主键，自增ID |
| `scheduling_result` | INT | - | NOT NULL | - | 调度结果ID（外键） |
| `total_makespan` | INT | - | NOT NULL | 0 | 总完工时间（天） |
| `average_processing_time` | FLOAT | - | NOT NULL | 0.0 | 平均处理时间（天） |
| `total_output_value` | FLOAT | - | NOT NULL | 0.0 | 总产值 |
| `overall_efficiency` | FLOAT | - | NOT NULL | 0.0 | 整体效率（%） |
| `resource_utilization_rate` | FLOAT | - | NOT NULL | 0.0 | 资源利用率（%） |
| `load_balance_index` | FLOAT | - | NOT NULL | 0.0 | 负载均衡指数 |
| `on_time_completion_rate` | FLOAT | - | NOT NULL | 0.0 | 按时完工率（%） |
| `average_delay_days` | FLOAT | - | NOT NULL | 0.0 | 平均延期天数 |
| `constraint_violation_count` | INT | - | NOT NULL | 0 | 约束违反数量 |
| `constraint_satisfaction_rate` | FLOAT | - | NOT NULL | 0.0 | 约束满足率（%） |
| `created_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 创建时间 |
| `updated_at` | DATETIME | - | NOT NULL | CURRENT_TIMESTAMP | 更新时间 |

**索引**:
- PRIMARY KEY (`id`)
- INDEX `idx_scheduling_result` (`scheduling_result`)
- INDEX `idx_overall_efficiency` (`overall_efficiency`)
- INDEX `idx_load_balance_index` (`load_balance_index`)
- FOREIGN KEY (`scheduling_result`) REFERENCES `scheduling_results`(`id`) ON DELETE CASCADE

## 新增功能说明

### DQN算法集成
- **训练进度监控**: 实时记录训练过程中的各项指标
- **批量训练支持**: 支持多批次训练结果对比
- **模型文件管理**: 自动保存和管理训练好的模型文件
- **结果统计分析**: 提供详细的训练结果统计和分析功能

### 数据库输入功能
- **直接数据读取**: 算法可以直接从数据库读取数据，无需重复上传文件
- **快速调度**: 支持快速调度功能，提高调度效率
- **数据一致性**: 确保数据的一致性和完整性

### 增强的API接口
- **完整的CRUD操作**: 支持分段和胎位信息的完整增删改查
- **文件管理**: 完善的文件上传和管理功能
- **调度历史**: 完整的调度历史记录和查询功能 