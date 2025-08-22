# 分段胎位调度算法后端

基于Django + MySQL的分段胎位调度算法后端系统，提供RESTful API接口与Vue前端连接。支持基础调度算法、增强学习算法(DQN)和自定义组合算法。

## 项目结构

```
project/                           # 项目根目录
├── backend/                       # Django后端应用
│   ├── app/                      # 主应用
│   │   ├── models/              # 数据模型：分段信息模型、胎位信息模型、调度结果模型
│   │   ├── serializers/         # 序列化器
│   │   ├── views/               # 视图，API接口视图
│   │   ├── tasks/               # 算法服务，封装
│   │   ├── management/          # 管理命令DQN调度命令
│   │   ├── migrations/          # 数据库迁移
│   │   ├── admin.py            # 管理后台
│   │   ├── apps.py             # 应用配置
│   │   └── urls.py             # 应用路由
│   ├── backend/                 # Django项目框架配置
│   ├── media/                   # 上传文件存储
│   ├── requirements.txt         # Python依赖包
│   ├── setup.py                # 安装配置
│   └── manage.py               # Django管理脚本
├── taiweifenduansuanfa/         # 核心算法模块
└── 项目结构文档.txt            # 项目结构说明
```

## 安装和配置

### 1. 环境要求
- Python 3.8+
- MySQL 5.7+
- Django 4.2+
- PyTorch 1.8+ (用于DQN算法)

### 2. 安装依赖
```bash
cd backend
pip install -r requirements.txt
```

### 3. 数据库配置
在 `backend/settings.py` 中配置MySQL连接：
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'segment_scheduling_db',
        'USER': 'root',
        'PASSWORD': '123456',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### 4. 创建数据库
```sql
CREATE DATABASE segment_scheduling_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 5. 创建DQN相关表
```bash
mysql -u root -p segment_scheduling_db < create_dqn_tables.sql
```

### 6. 运行迁移
```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. 创建超级用户
```bash
python manage.py createsuperuser
```

### 8. 启动服务
```bash
python manage.py runserver
```

## API接口

### 调度算法接口

#### 1. 运行调度算法（文件输入）
- **URL**: `POST /api/schedule/`
- **参数**:
  - `mold`: 胎位信息Excel文件
  - `segment`: 分段信息Excel文件
  - `init_position`: 初始胎位信息Excel文件（可选）
  - `name`: 任务名称
  - `description`: 任务描述
  - `algorithm_type`: 算法类型 (SchedulingSystem|Enhanced|Custom)
  - `rule`: 调度规则（仅基础算法）
  - `dqn_params`: DQN参数（仅增强学习算法）
  - `custom_params`: 自定义参数（仅组合算法）

#### 2. 运行调度算法（数据库输入）
- **URL**: `POST /api/schedule-from-database/`
- **参数**:
  - `name`: 任务名称
  - `description`: 任务描述
  - `algorithm_type`: 算法类型
  - `rule`: 调度规则
  - `use_database`: true
  - `dqn_params`: DQN参数（可选）

#### 3. 快速调度（数据库输入）
- **URL**: `GET /api/quick-schedule/`
- **参数**:
  - `algorithm_type`: 算法类型 (basic|enhanced|custom)
  - `rule`: 调度规则（可选）

#### 4. 查询调度历史
- **URL**: `GET /api/schedule/history/`
- **参数**:
  - `page`: 页码
  - `page_size`: 每页数量
  - `status`: 状态过滤
  - `algorithm_type`: 算法类型过滤

#### 5. 获取调度详情
- **URL**: `GET /api/schedule/{id}/`

#### 6. 下载调度结果
- **URL**: `GET /api/schedule/{id}/download/`

### DQN算法专用接口

#### 1. 运行DQN调度算法
- **URL**: `POST /api/dqn/`
- **参数**:
  - `episodes`: 训练轮次 (1-1000)
  - `batch_size`: 批次大小 (32-512)
  - `seed`: 随机种子
  - `save_interval`: 保存间隔

#### 2. 获取DQN训练进度
- **URL**: `GET /api/dqn/progress/`
- **参数**:
  - `seed`: 随机种子（可选）
  - `limit`: 返回记录数量（默认100）

#### 3. 获取DQN最终结果
- **URL**: `GET /api/dqn/final-results/`
- **参数**:
  - `seed`: 随机种子（可选）
  - `limit`: 返回记录数量（默认10）

### 数据管理接口

#### 1. 分段信息管理
- **URL**: `GET /api/segments/` - 获取分段列表
- **URL**: `POST /api/segments/create/` - 创建分段
- **URL**: `GET /api/segments/{id}/` - 获取分段详情
- **URL**: `PUT /api/segments/{id}/update/` - 更新分段
- **URL**: `DELETE /api/segments/{id}/delete/` - 删除分段

#### 2. 胎位信息管理
- **URL**: `GET /api/mold-positions/` - 获取胎位列表
- **URL**: `POST /api/mold-positions/create/` - 创建胎位
- **URL**: `GET /api/mold-positions/{id}/` - 获取胎位详情
- **URL**: `PUT /api/mold-positions/{id}/update/` - 更新胎位
- **URL**: `DELETE /api/mold-positions/{id}/delete/` - 删除胎位

#### 3. 调度详情管理
- **URL**: `GET /api/segment-scheduling-details/` - 获取分段调度详情列表
- **URL**: `GET /api/segment-scheduling-details/{id}/` - 获取分段调度详情
- **URL**: `GET /api/mold-position-utilizations/` - 获取胎位利用率列表
- **URL**: `GET /api/mold-position-utilizations/{id}/` - 获取胎位利用率详情
- **URL**: `GET /api/abnormal-segments/` - 获取异常分段列表
- **URL**: `GET /api/scheduling-summaries/` - 获取调度汇总列表
- **URL**: `GET /api/scheduling-summaries/{id}/` - 获取调度汇总详情
- **URL**: `GET /api/scheduling-details/{scheduling_result_id}/` - 根据调度结果ID获取完整调度详情

### 文件管理接口

#### 3. 上传文件
- **URL**: `POST /api/upload/`
- **参数**:
  - `file`: 文件
  - `file_type`: 文件类型 (mold|segment|init_position|other)

#### 4. 获取文件列表
- **URL**: `GET /api/files/`

### 其他接口

#### 1. 获取算法信息
- **URL**: `GET /api/algorithms/`

#### 2. 数据验证
- **URL**: `GET /api/validate-data/`

#### 3. 统计信息
- **URL**: `GET /api/statistics/`

## 数据模型

### Segment (分段信息)
- 基本信息：船号、分段号、类型等
- 尺寸信息：长度、宽度、高度、重量等
- 时间信息：上胎日期、建造周期、最早/最晚开工时间等
- 调度信息：实际开始/结束时间、分配的胎位等
- 特殊属性：组合分段、成对分段、延期计算等

### MoldPosition (胎位信息)
- 基本信息：胎位编号、描述、区域等
- 尺寸信息：长度、宽度、高度、面积等
- 能力信息：起重能力、劳务队等
- 状态信息：是否占用、当前分段等
- 记录信息：已在该胎位的分段记录、剩余空间记录等

### SchedulingResult (调度结果)
- 任务信息：名称、描述、算法类型等
- 输入文件：胎位文件、分段文件、初始胎位文件
- 结果统计：总分段数、已调度数、异常数等
- 结果文件：Excel文件路径
- 状态信息：处理状态、错误信息、时间记录等

### UploadedFile (上传文件)
- 文件信息：名称、大小、路径等
- 处理信息：处理状态、错误信息等
- 数据统计：总记录数、有效记录数等
- 自动功能：文件大小计算、扩展名提取等

### DQN相关表
- `dqn_training_progress`: DQN训练进度表
- `dqn_batch_results`: DQN批量训练结果表
- `dqn_training_summary`: DQN训练摘要表
- `dqn_training_details`: DQN训练详细数据表
- `dqn_final_results`: DQN最终结果表
- `dqn_model_files`: DQN模型文件表

### 调度详情相关表
- `segment_scheduling_details`: 分段调度详情表
- `abnormal_segments`: 异常分段表
- `mold_position_utilizations`: 胎位利用率表
- `scheduling_summaries`: 调度汇总表

## 核心算法

系统完整封装了三个核心算法文件：

### 1. 基础调度算法 (rules_schedule.py)
- **SchedulingSystem**: 基于规则的调度算法
- **功能**: 成对分段调度、组合分段调度、普通分段调度
- **特点**: 计算速度快，适合标准调度需求
- **规则**: 响应最早胎位、最小面积胎位、组合规则等

### 2. 增强学习算法 (main_CGDQN_pytorch_balance.py)
- **SchedulingEnvironment**: 增强学习环境
- **DQNAgent**: 深度Q网络智能体
- **功能**: 自适应优化调度策略
- **特点**: 调度效果好，适合复杂场景
- **参数**: 训练轮次、批次大小、探索率、学习率等

### 3. 自定义组合算法 (algorithm_service.py)
- **AlgorithmService**: 统一算法服务类
- **功能**: 组合多种算法，比较结果选择最佳方案
- **特点**: 支持算法对比，选择最优结果
- **策略**: 可配置使用基础算法、增强学习算法或两者结合

### 4. 数据输入处理 (input.py)
- **input_info**: 数据输入主函数
- **BuildMold**: 胎位信息构建
- **InitialPosition**: 初始胎位处理
- **read_segments**: 分段信息读取
- **支持**: 文件输入和数据库输入两种方式

## 数据输入方式

### 1. 文件输入（传统方式）
- 上传Excel/CSV文件
- 系统解析并存储到数据库
- 算法从文件读取数据执行

### 2. 数据库输入（新增功能）
- 直接使用数据库中已存储的数据
- 无需重复上传文件
- 支持快速调度和批量处理
- 提高调度效率

## 前端对接

### Vue.js 接口调用示例

```javascript
// 基础调度算法（文件输入）
const formData = new FormData();
formData.append('mold', moldFile);
formData.append('segment', segmentFile);
formData.append('name', '基础调度任务');
formData.append('algorithm_type', 'SchedulingSystem');
formData.append('rule', 'responses_area_position and least_area_position');

const response = await fetch('/api/schedule/', {
  method: 'POST',
  body: formData
});

// 增强学习算法（文件输入）
const enhancedFormData = new FormData();
enhancedFormData.append('mold', moldFile);
enhancedFormData.append('segment', segmentFile);
enhancedFormData.append('name', '增强学习调度任务');
enhancedFormData.append('algorithm_type', 'Enhanced');
enhancedFormData.append('dqn_params', JSON.stringify({
  episodes: 100,
  batch_size: 32,
  epsilon: 1.0,
  epsilon_min: 0.01,
  epsilon_decay: 0.995,
  learning_rate: 0.001,
  gamma: 0.95,
  memory_size: 2000,
  seed: 43,
  save_interval: 5
}));

const enhancedResponse = await fetch('/api/schedule/', {
  method: 'POST',
  body: enhancedFormData
});

// 数据库输入调度
const dbResponse = await fetch('/api/schedule-from-database/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    name: '数据库调度任务',
    description: '从数据库读取数据',
    algorithm_type: 'Enhanced',
    use_database: true,
    dqn_params: {
      episodes: 50,
      batch_size: 64,
      seed: 43
    }
  })
});

// 快速调度
const quickResponse = await fetch('/api/quick-schedule/?algorithm_type=basic&rule=responses_area_position and least_area_position');

// DQN算法专用接口
const dqnResponse = await fetch('/api/dqn/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    episodes: 3,
    batch_size: 128,
    seed: 43,
    save_interval: 5
  })
});

// 获取DQN训练进度
const progressResponse = await fetch('/api/dqn/progress/?seed=43&limit=100');

// 获取DQN最终结果
const finalResultsResponse = await fetch('/api/dqn/final-results/?seed=43&limit=10');

// 获取算法信息
const algorithmInfo = await fetch('/api/algorithms/').then(r => r.json());

// 获取调度历史
const history = await fetch('/api/schedule/history/?page=1&page_size=20&status=completed').then(r => r.json());

// 数据管理
const segments = await fetch('/api/segments/').then(r => r.json());
const moldPositions = await fetch('/api/mold-positions/').then(r => r.json());

// 下载结果文件
window.open(`/api/schedule/${scheduleId}/download/`);

// 获取调度详情
const schedulingDetails = await fetch(`/api/scheduling-details/${scheduleId}/`).then(r => r.json());

// 获取分段调度详情
const segmentDetails = await fetch('/api/segment-scheduling-details/?scheduling_result_id=1&page=1&page_size=20').then(r => r.json());

// 获取胎位利用率
const positionUtilizations = await fetch('/api/mold-position-utilizations/?scheduling_result_id=1&page=1&page_size=20').then(r => r.json());

// 获取异常分段
const abnormalSegments = await fetch('/api/abnormal-segments/?scheduling_result_id=1&page=1&page_size=20').then(r => r.json());

// 获取调度汇总
const schedulingSummary = await fetch('/api/scheduling-summaries/?scheduling_result_id=1&page=1&page_size=20').then(r => r.json());

## 算法参数配置

### 基础算法参数
```json
{
  "rule": "responses_area_position and least_area_position"
}
```

### 增强学习算法参数
```json
{
  "episodes": 100,        // 训练轮数
  "batch_size": 32,       // 批次大小
  "epsilon": 1.0,         // 探索率初始值
  "epsilon_min": 0.01,    // 最小探索率
  "epsilon_decay": 0.995, // 探索率衰减
  "learning_rate": 0.001, // 学习率
  "gamma": 0.95,          // 折扣因子
  "memory_size": 2000,    // 经验回放缓冲区大小
  "seed": 43,             // 随机种子
  "save_interval": 5      // 保存间隔
}
```

### 自定义组合算法参数
```json
{
  "use_basic": true,      // 使用基础算法
  "use_enhanced": true,   // 使用增强学习算法
  "compare_results": true, // 比较结果
  "optimization_level": "medium" // 优化级别
}
```

## 注意事项

1. **算法文件**: 确保算法文件路径正确，系统会自动导入核心算法模块
2. **文件限制**: 文件上传大小限制为50MB，支持.xlsx, .xls, .csv格式
3. **数据库**: 使用UTF-8编码以支持中文，建议定期备份
4. **DQN训练**: 训练时间较长，建议在服务器环境下运行，注意GPU内存
5. **跨域设置**: 已配置支持前端开发
6. **数据一致性**: 使用数据库输入时确保数据完整性
7. **内存使用**: DQN算法内存占用较大，注意系统资源

## 开发说明

- **核心算法文件**（input.py, rules_schedule.py, main_CGDQN_pytorch_balance.py）不应修改
- **新增功能**应通过封装现有算法实现
- **API接口**遵循RESTful设计规范
- **所有接口**都返回统一的JSON格式响应
- **DQN算法**需要PyTorch环境，建议使用GPU加速
- **数据库设计**支持扩展，新增表结构不影响现有功能

## 文档说明

- `ALGORITHM_GUIDE.md`: 详细的算法使用指南
- `DATABASE_SCHEMA.md`: 完整的数据库结构文档
- `create_dqn_tables.sql`: DQN相关表创建脚本
- `API_DOCUMENTATION.md`: API接口详细文档 