from django.db import models
from django.utils import timezone
import json


class DQNTrainingSummary(models.Model):
    """DQN训练摘要模型"""
    
    id = models.AutoField(primary_key=True)
    seed = models.IntegerField(verbose_name='随机种子')
    segments_count = models.IntegerField(verbose_name='分段数量')
    episodes = models.IntegerField(verbose_name='训练轮次')
    total_episodes = models.IntegerField(verbose_name='总轮次数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        db_table = 'dqn_training_summary'
        verbose_name = 'DQN训练摘要'
        verbose_name_plural = 'DQN训练摘要'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"训练摘要_{self.seed}_{self.segments_count}分段_{self.created_at.strftime('%Y%m%d_%H%M')}"


class DQNTrainingDetails(models.Model):
    """DQN训练详情模型"""
    
    id = models.AutoField(primary_key=True)
    summary = models.ForeignKey(DQNTrainingSummary, on_delete=models.CASCADE, 
                               related_name='training_details', verbose_name='训练摘要')
    episode = models.IntegerField(verbose_name='轮次')
    makespan = models.DateTimeField(verbose_name='完工时间')
    reward = models.FloatField(verbose_name='奖励值')
    epsilon = models.FloatField(verbose_name='探索率')
    load_balance = models.FloatField(verbose_name='负载均衡指标')
    std_segments = models.FloatField(verbose_name='分段标准差')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        db_table = 'dqn_training_details'
        verbose_name = 'DQN训练详情'
        verbose_name_plural = 'DQN训练详情'
        ordering = ['summary', 'episode']
    
    def __str__(self):
        return f"训练详情_{self.summary.id}_轮次{self.episode}"


class DQNTrainingProgress(models.Model):
    """DQN训练进度模型"""
    
    id = models.AutoField(primary_key=True)
    episode = models.IntegerField(verbose_name='当前轮次')
    total_episodes = models.IntegerField(verbose_name='总轮次数')
    seed = models.IntegerField(verbose_name='随机种子')
    segments_count = models.IntegerField(verbose_name='分段数量')
    makespan = models.DateTimeField(verbose_name='完工时间')
    reward = models.FloatField(verbose_name='奖励值')
    epsilon = models.FloatField(verbose_name='探索率')
    std_value = models.FloatField(verbose_name='标准差')
    monthly_std_segments = models.FloatField(verbose_name='月度分段标准差')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        db_table = 'dqn_training_progress'
        verbose_name = 'DQN训练进度'
        verbose_name_plural = 'DQN训练进度'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"训练进度_{self.seed}_轮次{self.episode}_{self.created_at.strftime('%Y%m%d_%H%M')}"


class DQNBatchResults(models.Model):
    """DQN批量训练结果模型"""
    
    id = models.AutoField(primary_key=True)
    batch_num = models.IntegerField(verbose_name='批次号')
    seed = models.IntegerField(verbose_name='随机种子')
    segments_count = models.IntegerField(verbose_name='分段数量')
    episodes_completed = models.IntegerField(verbose_name='已完成轮次数')
    
    # 历史数据（JSON格式存储）
    makespan_history = models.TextField(verbose_name='完工时间历史')
    reward_history = models.TextField(verbose_name='奖励历史')
    epsilon_history = models.TextField(verbose_name='探索率历史')
    std_value_history = models.TextField(verbose_name='标准差历史')
    std_segments_history = models.TextField(verbose_name='分段标准差历史')
    
    # 最佳轮次记录
    best_makespan_episode = models.TextField(verbose_name='最佳完工时间轮次')
    best_std_dev_value_episode = models.TextField(verbose_name='最佳标准差轮次')
    best_monthly_std_segments_episode = models.TextField(verbose_name='最佳月度分段标准差轮次')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        db_table = 'dqn_batch_results'
        verbose_name = 'DQN批量训练结果'
        verbose_name_plural = 'DQN批量训练结果'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"批量结果_{self.seed}_批次{self.batch_num}_{self.created_at.strftime('%Y%m%d_%H%M')}"
    
    def get_makespan_history(self):
        """获取完工时间历史数据"""
        try:
            return json.loads(self.makespan_history)
        except (json.JSONDecodeError, TypeError):
            return []
    
    def get_reward_history(self):
        """获取奖励历史数据"""
        try:
            return json.loads(self.reward_history)
        except (json.JSONDecodeError, TypeError):
            return []
    
    def get_epsilon_history(self):
        """获取探索率历史数据"""
        try:
            return json.loads(self.epsilon_history)
        except (json.JSONDecodeError, TypeError):
            return []
    
    def get_std_value_history(self):
        """获取标准差历史数据"""
        try:
            return json.loads(self.std_value_history)
        except (json.JSONDecodeError, TypeError):
            return []
    
    def get_std_segments_history(self):
        """获取分段标准差历史数据"""
        try:
            return json.loads(self.std_segments_history)
        except (json.JSONDecodeError, TypeError):
            return []
    
    def get_best_makespan_episode(self):
        """获取最佳完工时间轮次"""
        try:
            return json.loads(self.best_makespan_episode)
        except (json.JSONDecodeError, TypeError):
            return []
    
    def get_best_std_dev_value_episode(self):
        """获取最佳标准差轮次"""
        try:
            return json.loads(self.best_std_dev_value_episode)
        except (json.JSONDecodeError, TypeError):
            return []
    
    def get_best_monthly_std_segments_episode(self):
        """获取最佳月度分段标准差轮次"""
        try:
            return json.loads(self.best_monthly_std_segments_episode)
        except (json.JSONDecodeError, TypeError):
            return []


class DQNFinalResults(models.Model):
    """DQN最终调度结果模型"""
    
    id = models.AutoField(primary_key=True)
    seed = models.IntegerField(verbose_name='随机种子')
    segments_count = models.IntegerField(verbose_name='分段数量')
    episodes = models.IntegerField(verbose_name='训练轮次')
    final_makespan = models.DateTimeField(verbose_name='最终完工时间')
    final_reward = models.FloatField(verbose_name='最终奖励值')
    final_epsilon = models.FloatField(verbose_name='最终探索率')
    final_std_value = models.FloatField(verbose_name='最终标准差')
    final_monthly_std_segments = models.FloatField(verbose_name='最终月度分段标准差')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        db_table = 'dqn_final_results'
        verbose_name = 'DQN最终调度结果'
        verbose_name_plural = 'DQN最终调度结果'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"最终结果_{self.seed}_{self.segments_count}分段_{self.created_at.strftime('%Y%m%d_%H%M')}"
