-- DQN训练结果数据库表创建脚本

-- 1. DQN训练进度表
CREATE TABLE IF NOT EXISTS dqn_training_progress (
    id INT AUTO_INCREMENT PRIMARY KEY,
    episode INT NOT NULL COMMENT '当前训练轮次',
    total_episodes INT NOT NULL COMMENT '总训练轮次',
    seed INT NOT NULL COMMENT '随机种子',
    segments_count INT NOT NULL COMMENT '分段数量',
    makespan DATETIME COMMENT '最大完工时间',
    reward DECIMAL(10,4) COMMENT '奖励值',
    epsilon DECIMAL(10,6) COMMENT '探索率',
    std_value DECIMAL(10,4) COMMENT '标准差',
    monthly_std_segments DECIMAL(10,4) COMMENT '月度分段标准差',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_seed_episode (seed, episode),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='DQN训练进度表';

-- 2. DQN批量训练结果表
CREATE TABLE IF NOT EXISTS dqn_batch_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    batch_num INT NOT NULL COMMENT '批次编号',
    seed INT NOT NULL COMMENT '随机种子',
    segments_count INT NOT NULL COMMENT '分段数量',
    episodes_completed INT NOT NULL COMMENT '已完成的训练轮次',
    makespan_history JSON COMMENT '完工时间历史',
    reward_history JSON COMMENT '奖励历史',
    epsilon_history JSON COMMENT '探索率历史',
    std_value_history JSON COMMENT '标准差历史',
    std_segments_history JSON COMMENT '分段标准差历史',
    best_makespan_episode JSON COMMENT '最佳完工时间轮次',
    best_std_dev_velue_episode JSON COMMENT '最佳标准差轮次',
    best_monthly_std_segments_episode JSON COMMENT '最佳月度标准差轮次',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_seed_batch (seed, batch_num),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='DQN批量训练结果表';

-- 3. DQN训练摘要表
CREATE TABLE IF NOT EXISTS dqn_training_summary (
    id INT AUTO_INCREMENT PRIMARY KEY,
    seed INT NOT NULL COMMENT '随机种子',
    segments_count INT NOT NULL COMMENT '分段数量',
    episodes INT NOT NULL COMMENT '训练轮次',
    total_episodes INT NOT NULL COMMENT '总轮次',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_seed (seed),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='DQN训练摘要表';

-- 4. DQN训练详细数据表
CREATE TABLE IF NOT EXISTS dqn_training_details (
    id INT AUTO_INCREMENT PRIMARY KEY,
    summary_id INT NOT NULL COMMENT '训练摘要ID',
    episode INT NOT NULL COMMENT '训练轮次',
    makespan DATETIME COMMENT '完工时间',
    reward DECIMAL(10,4) COMMENT '奖励值',
    epsilon DECIMAL(10,6) COMMENT '探索率',
    load_balance DECIMAL(10,4) COMMENT '负载均衡度',
    std_segments DECIMAL(10,4) COMMENT '分段标准差',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (summary_id) REFERENCES dqn_training_summary(id) ON DELETE CASCADE,
    INDEX idx_summary_episode (summary_id, episode),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='DQN训练详细数据表';

-- 5. DQN最终结果表
CREATE TABLE IF NOT EXISTS dqn_final_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    seed INT NOT NULL COMMENT '随机种子',
    segments_count INT NOT NULL COMMENT '分段数量',
    episodes INT NOT NULL COMMENT '训练轮次',
    final_makespan DATETIME COMMENT '最终完工时间',
    final_reward DECIMAL(10,4) COMMENT '最终奖励值',
    final_epsilon DECIMAL(10,6) COMMENT '最终探索率',
    final_std_value DECIMAL(10,4) COMMENT '最终标准差',
    final_monthly_std_segments DECIMAL(10,4) COMMENT '最终月度分段标准差',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_seed (seed),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='DQN最终结果表';

-- 6. DQN模型文件表
CREATE TABLE IF NOT EXISTS dqn_model_files (
    id INT AUTO_INCREMENT PRIMARY KEY,
    seed INT NOT NULL COMMENT '随机种子',
    segments_count INT NOT NULL COMMENT '分段数量',
    episode INT NOT NULL COMMENT '训练轮次',
    model_path VARCHAR(500) NOT NULL COMMENT '模型文件路径',
    model_size BIGINT COMMENT '模型文件大小(字节)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_seed_episode (seed, episode),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='DQN模型文件表';

-- 创建视图：DQN训练统计视图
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

-- 创建视图：DQN训练进度视图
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

-- 插入示例数据（可选）
-- INSERT INTO dqn_training_progress (episode, total_episodes, seed, segments_count, makespan, reward, epsilon, std_value, monthly_std_segments) 
-- VALUES (1, 10, 42, 100, NOW(), 0.5, 0.9, 0.1, 0.05);

-- 显示创建的表
SHOW TABLES LIKE 'dqn_%';

-- 显示表结构
DESCRIBE dqn_training_progress;
DESCRIBE dqn_batch_results;
DESCRIBE dqn_training_summary;
DESCRIBE dqn_training_details;
DESCRIBE dqn_final_results;
DESCRIBE dqn_model_files; 