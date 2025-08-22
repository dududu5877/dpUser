from rest_framework import serializers
from app.models import (
    DQNTrainingSummary,
    DQNTrainingDetails,
    DQNTrainingProgress,
    DQNBatchResults,
    DQNFinalResults
)


class DQNTrainingSummarySerializer(serializers.ModelSerializer):
    """DQN训练摘要序列化器"""
    
    class Meta:
        model = DQNTrainingSummary
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class DQNTrainingDetailsSerializer(serializers.ModelSerializer):
    """DQN训练详情序列化器"""
    
    summary = DQNTrainingSummarySerializer(read_only=True)
    
    class Meta:
        model = DQNTrainingDetails
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class DQNTrainingProgressSerializer(serializers.ModelSerializer):
    """DQN训练进度序列化器"""
    
    class Meta:
        model = DQNTrainingProgress
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class DQNBatchResultsSerializer(serializers.ModelSerializer):
    """DQN批量训练结果序列化器"""
    
    # 添加计算字段，用于前端显示
    makespan_history_data = serializers.SerializerMethodField()
    reward_history_data = serializers.SerializerMethodField()
    epsilon_history_data = serializers.SerializerMethodField()
    std_value_history_data = serializers.SerializerMethodField()
    std_segments_history_data = serializers.SerializerMethodField()
    best_makespan_episode_data = serializers.SerializerMethodField()
    best_std_dev_value_episode_data = serializers.SerializerMethodField()
    best_monthly_std_segments_episode_data = serializers.SerializerMethodField()
    
    class Meta:
        model = DQNBatchResults
        fields = '__all__'
        read_only_fields = ['id', 'created_at']
    
    def get_makespan_history_data(self, obj):
        """获取完工时间历史数据"""
        return obj.get_makespan_history()
    
    def get_reward_history_data(self, obj):
        """获取奖励历史数据"""
        return obj.get_reward_history()
    
    def get_epsilon_history_data(self, obj):
        """获取探索率历史数据"""
        return obj.get_epsilon_history()
    
    def get_std_value_history_data(self, obj):
        """获取标准差历史数据"""
        return obj.get_std_value_history()
    
    def get_std_segments_history_data(self, obj):
        """获取分段标准差历史数据"""
        return obj.get_std_segments_history()
    
    def get_best_makespan_episode_data(self, obj):
        """获取最佳完工时间轮次数据"""
        return obj.get_best_makespan_episode()
    
    def get_best_std_dev_value_episode_data(self, obj):
        """获取最佳标准差轮次数据"""
        return obj.get_best_std_dev_value_episode()
    
    def get_best_monthly_std_segments_episode_data(self, obj):
        """获取最佳月度分段标准差轮次数据"""
        return obj.get_best_monthly_std_segments_episode()


class DQNFinalResultsSerializer(serializers.ModelSerializer):
    """DQN最终调度结果序列化器"""
    
    class Meta:
        model = DQNFinalResults
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


# 组合序列化器，用于显示完整的训练信息
class DQNTrainingSummaryWithDetailsSerializer(serializers.ModelSerializer):
    """DQN训练摘要及详情序列化器"""
    
    training_details = DQNTrainingDetailsSerializer(many=True, read_only=True)
    
    class Meta:
        model = DQNTrainingSummary
        fields = '__all__'
        read_only_fields = ['id', 'created_at']
