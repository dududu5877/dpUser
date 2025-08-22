# DQN算法与Django数据库集成说明

## 概述

本项目将DQN（Deep Q-Network）强化学习算法与Django后端系统集成，实现了分段调度算法的自动化运行和结果管理。

## 功能特性

- ✅ DQN强化学习算法集成
- ✅ 自动数据读取（从MySQL数据库）
- ✅ 调度结果自动保存到Django数据库
- ✅ RESTful API接口
- ✅ Django管理命令
- ✅ 完整的增删改查功能
- ✅ 文件导出和下载
- ✅ 训练过程可视化

## 系统架构

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   DQN算法模块   │    │   Django后端    │    │   MySQL数据库   │
│                 │    │                 │    │                 │
│ - 强化学习环境  │◄──►│ - 模型管理      │◄──►│ - 分段信息      │
│ - 神经网络      │    │ - API接口       │    │ - 胎位信息      │
│ - 训练逻辑      │    │ - 文件管理      │    │ - 调度结果      │
│ - 结果导出      │    │ - 用户界面      │    │ - 上传文件      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 安装和配置

### 1. 环境要求

- Python 3.8+
- Django 3.2+
- PyTorch 1.9+
- MySQL 5.7+
- 其他依赖见 `requirements.txt`

### 2. 安装依赖

```bash
# 安装Python依赖
pip install -r requirements.txt

# 安装PyTorch（根据你的CUDA版本）
pip install torch torchvision torchaudio
```

### 3. 数据库配置

确保MySQL数据库已正确配置，并在 `taiweifenduansuanfa/config.py` 中设置正确的数据库连接参数。

### 4. Django设置

```bash
# 进入backend目录
cd backend

# 运行数据库迁移
python manage.py makemigrations
python manage.py migrate

# 创建超级用户（可选）
python manage.py createsuperuser
```

## 使用方法

### 方法1: 使用Django管理命令

```bash
# 进入backend目录
cd backend

# 运行DQN算法（使用默认参数）
python manage.py run_dqn_scheduling

# 使用自定义参数
python manage.py run_dqn_scheduling \
    --episodes 10 \
    --batch-size 256 \
    --seed 42 \
    --save-interval 5
```

参数说明：
- `--episodes`: 训练轮次数量（默认: 3）
- `--batch-size`: 批次大小（默认: 128）
- `--seed`: 随机种子（默认: 43）
- `--save-interval`: 模型保存间隔（默认: 5）

### 方法2: 使用RESTful API

```bash
# 启动Django服务器
cd backend
python manage.py runserver

# 调用DQN API
curl -X POST http://localhost:8000/api/dqn/ \
  -H "Content-Type: application/json" \
  -d '{
    "episodes": 5,
    "batch_size": 128,
    "seed": 42,
    "save_interval": 5
  }'
```

### 方法3: 直接运行Python脚本

```bash
# 运行原始DQN算法（会同时保存到MySQL和Django）
cd taiweifenduansuanfa
python main_CGDQN_pytorch_balance.py
```

## API接口文档

### 1. 运行DQN算法

**POST** `/api/dqn/`

请求参数：
```json
{
  "episodes": 5,        // 训练轮次
  "batch_size": 128,    // 批次大小
  "seed": 42,          // 随机种子
  "save_interval": 5    // 模型保存间隔
}
```

响应示例：
```json
{
  "success": true,
  "message": "DQN调度算法执行成功",
  "data": {
    "output": "算法执行日志...",
    "parameters": {
      "episodes": 5,
      "batch_size": 128,
      "seed": 42,
      "save_interval": 5
    }
  }
}
```

### 2. 查询调度历史

**GET** `/api/schedule/history/`

查询参数：
- `page`: 页码（默认: 1）
- `page_size`: 每页数量（默认: 20）
- `status`: 状态过滤
- `algorithm_type`: 算法类型过滤

### 3. 获取调度详情

**GET** `/api/schedule/{schedule_id}/`

### 4. 下载调度结果

**GET** `/api/schedule/{schedule_id}/download/`

## 数据库模型

### SchedulingResult 模型

```python
class SchedulingResult(models.Model):
    # 基本信息
    name = models.CharField(max_length=200)           # 任务名称
    description = models.TextField()                  # 任务描述
    
    # 输入文件
    mold_file = models.ForeignKey('UploadedFile')     # 胎位信息文件
    segment_file = models.ForeignKey('UploadedFile')  # 分段信息文件
    init_position_file = models.ForeignKey('UploadedFile')  # 初始胎位信息文件
    
    # 调度参数
    algorithm_type = models.CharField(max_length=50)  # 算法类型
    rule = models.CharField(max_length=100)           # 调度规则
    
    # 结果统计
    total_segments = models.IntegerField()            # 总分段数
    scheduled_segments = models.IntegerField()        # 已调度分段数
    abnormal_segments = models.IntegerField()         # 异常分段数
    max_makespan = models.IntegerField()              # 最大完工时间
    max_finish_time = models.DateTimeField()          # 最晚完工时间
    
    # 结果文件
    result_file_path = models.CharField(max_length=500)  # 结果文件路径
    
    # 状态信息
    status = models.CharField(max_length=20)          # 状态
    error_message = models.TextField()                # 错误信息
    
    # 时间信息
    started_at = models.DateTimeField()               # 开始时间
    completed_at = models.DateTimeField()             # 完成时间
    created_at = models.DateTimeField()               # 创建时间
    updated_at = models.DateTimeField()               # 更新时间
```

## 文件结构

```
project/
├── backend/                          # Django后端
│   ├── app/
│   │   ├── models/                   # 数据模型
│   │   ├── views/                    # API视图
│   │   ├── serializers/              # 序列化器
│   │   └── management/commands/      # Django管理命令
│   └── backend/                      # Django设置
├── taiweifenduansuanfa/              # DQN算法模块
│   ├── main_CGDQN_pytorch_balance.py # 主算法文件
│   ├── mysql_input.py               # 数据库输入
│   └── EnhanceDQN_data_export/      # 输出目录
└── test_dqn_integration.py          # 集成测试
```

## 输出文件

DQN算法运行后会生成以下文件：

1. **模型文件**: `EnhanceDQN_data_export/models/`
2. **训练数据**: `EnhanceDQN_data_export/data/`
3. **训练结果**: `EnhanceDQN_data_export/results/`
4. **可视化图表**: `EnhanceDQN_data_export/plots/`

## 测试

运行集成测试：

```bash
python test_dqn_integration.py
```

测试内容包括：
- 数据库连接测试
- DQN算法运行测试
- API端点测试
- 结果保存验证

## 常见问题

### 1. 数据库连接失败

检查 `taiweifenduansuanfa/config.py` 中的数据库配置是否正确。

### 2. Django模型导入错误

确保Django环境已正确设置：
```python
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.backend.settings')
django.setup()
```

### 3. 文件路径错误

确保所有相关目录都存在，算法会自动创建必要的目录。

### 4. 内存不足

减少 `batch_size` 参数或使用更少的训练轮次。

## 性能优化

1. **GPU加速**: 确保PyTorch支持CUDA
2. **批量处理**: 调整batch_size参数
3. **数据预处理**: 优化数据读取逻辑
4. **模型保存**: 合理设置保存间隔

## 扩展功能

1. **多算法支持**: 添加其他调度算法
2. **实时监控**: 添加训练过程实时监控
3. **参数调优**: 实现自动超参数优化
4. **分布式训练**: 支持多GPU训练

## 贡献指南

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

## 许可证

本项目采用 MIT 许可证。

## 联系方式

如有问题或建议，请提交 Issue 或联系开发团队。 