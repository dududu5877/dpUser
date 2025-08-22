#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
配置文件 - 集中管理数据库连接参数和其他配置
"""

import os

# 数据库配置
DATABASE_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '123456',
    'database': 'db_admin3',
    'charset': 'utf8mb4',
    'autocommit': True
}

# 文件路径配置
FILE_PATHS = {
    'segment_file': '数据导入/小尺寸分段信息表.xlsx',
    'position_file': '数据导入/胎位信息.xlsx',
    'initial_position_file': '数据导入/初始胎位信息.xlsx'
}

# 调度算法配置
SCHEDULING_CONFIG = {
    'episodes': 3,  # 训练轮数
    'batch_size': 128,  # 批次大小
    'learning_rate': 0.0005,  # 学习率
    'epsilon': 1.0,  # 初始探索率
    'epsilon_min': 0.0005,  # 最小探索率
    'epsilon_decay': 0.9995,  # 探索率衰减
    'gamma': 0.99,  # 折扣因子
    'memory_size': 2000,  # 记忆回放缓冲区大小
}

# 神经网络配置
NEURAL_NETWORK_CONFIG = {
    'hidden_layers': [512, 256, 128],  # 隐藏层神经元数量
    'dropout_rate': 0.2,  # Dropout比率
    'activation': 'relu',  # 激活函数
}

# 输出配置
OUTPUT_CONFIG = {
    'excel_output_dir': 'EnhanceDQN数据导出',
    'model_save_dir': 'EnhanceDQN数据导出/模型',
    'plot_save_dir': 'EnhanceDQN数据导出/绘图',
    'results_save_dir': 'EnhanceDQN数据导出'
}

# 日志配置
LOGGING_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': 'scheduling.log'
}

def get_database_config():
    """获取数据库配置"""
    return DATABASE_CONFIG.copy()

def get_file_paths():
    """获取文件路径配置"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    paths = {}
    for key, path in FILE_PATHS.items():
        paths[key] = os.path.join(current_dir, path)
    return paths

def get_scheduling_config():
    """获取调度算法配置"""
    return SCHEDULING_CONFIG.copy()

def get_neural_network_config():
    """获取神经网络配置"""
    return NEURAL_NETWORK_CONFIG.copy()

def get_output_config():
    """获取输出配置"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    config = {}
    for key, path in OUTPUT_CONFIG.items():
        config[key] = os.path.join(current_dir, path)
    return config

def create_output_directories():
    """创建输出目录"""
    output_config = get_output_config()
    for path in output_config.values():
        os.makedirs(path, exist_ok=True)

def validate_config():
    """验证配置的有效性"""
    errors = []
    
    # 验证数据库配置
    db_config = get_database_config()
    required_db_fields = ['host', 'port', 'user', 'password', 'database']
    for field in required_db_fields:
        if field not in db_config or not db_config[field]:
            errors.append(f"数据库配置缺少必要字段: {field}")
    
    # 验证文件路径
    file_paths = get_file_paths()
    for key, path in file_paths.items():
        if not os.path.exists(path):
            errors.append(f"文件不存在: {path}")
    
    # 验证调度配置
    scheduling_config = get_scheduling_config()
    if scheduling_config['episodes'] <= 0:
        errors.append("训练轮数必须大于0")
    if scheduling_config['batch_size'] <= 0:
        errors.append("批次大小必须大于0")
    
    return errors

def print_config():
    """打印当前配置"""
    print("=== 当前配置 ===")
    print("数据库配置:")
    db_config = get_database_config()
    for key, value in db_config.items():
        if key == 'password':
            print(f"  {key}: {'*' * len(str(value))}")
        else:
            print(f"  {key}: {value}")
    
    print("\n文件路径:")
    file_paths = get_file_paths()
    for key, path in file_paths.items():
        exists = "✓" if os.path.exists(path) else "✗"
        print(f"  {key}: {path} {exists}")
    
    print("\n调度算法配置:")
    scheduling_config = get_scheduling_config()
    for key, value in scheduling_config.items():
        print(f"  {key}: {value}")
    
    print("\n神经网络配置:")
    nn_config = get_neural_network_config()
    for key, value in nn_config.items():
        print(f"  {key}: {value}")

if __name__ == "__main__":
    print_config()
    
    errors = validate_config()
    if errors:
        print("\n❌ 配置验证失败:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("\n✅ 配置验证通过") 