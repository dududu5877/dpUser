from rest_framework import serializers
from ..models import SchedulingResult


class SchedulingResultSerializer(serializers.ModelSerializer):
    """调度结果序列化器"""
    
    processing_time = serializers.ReadOnlyField(help_text='处理时间')
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = SchedulingResult
        fields = [
            'id', 'name', 'description',
            'mold_file', 'segment_file', 'init_position_file',
            'algorithm_type', 'rule',
            'total_segments', 'scheduled_segments', 'abnormal_segments',
            'max_makespan', 'max_finish_time',
            'result_file', 'result_file_path',
            'status', 'status_display', 'error_message',
            'started_at', 'completed_at', 'processing_time',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'processing_time', 
            'status_display', 'started_at', 'completed_at'
        ]


class SchedulingResultListSerializer(serializers.ModelSerializer):
    """调度结果列表序列化器（简化版）"""
    
    processing_time = serializers.ReadOnlyField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    mold_file_name = serializers.CharField(source='mold_file.original_name', read_only=True)
    segment_file_name = serializers.CharField(source='segment_file.original_name', read_only=True)
    
    class Meta:
        model = SchedulingResult
        fields = [
            'id', 'name', 'description',
            'mold_file_name', 'segment_file_name',
            'algorithm_type', 'rule',
            'total_segments', 'scheduled_segments', 'abnormal_segments',
            'max_makespan', 'status', 'status_display', 'processing_time',
            'created_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'processing_time', 'status_display',
            'mold_file_name', 'segment_file_name'
        ]


class SchedulingResultCreateSerializer(serializers.ModelSerializer):
    """调度结果创建序列化器"""
    
    class Meta:
        model = SchedulingResult
        fields = [
            'name', 'description', 'mold_file', 'segment_file', 'init_position_file',
            'algorithm_type', 'rule'
        ]


class SchedulingResultUpdateSerializer(serializers.ModelSerializer):
    """调度结果更新序列化器"""
    
    class Meta:
        model = SchedulingResult
        fields = [
            'name', 'description', 'algorithm_type', 'rule'
        ] 