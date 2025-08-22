from rest_framework import serializers
from ..models.scheduling_result import (
    SegmentSchedulingDetail, AbnormalSegment, 
    MoldPositionUtilization, SchedulingSummary
)


class SegmentSchedulingDetailSerializer(serializers.ModelSerializer):
    """分段调度详情序列化器"""
    
    class Meta:
        model = SegmentSchedulingDetail
        fields = [
            'id', 'scheduling_result', 'segment_id', 'segment_type',
            'mold_position_id', 'mold_position_description',
            'scheduled_start_time', 'scheduled_finish_time',
            'delay_days', 'is_on_time', 'segment_length', 'segment_width',
            'segment_weight', 'building_period', 'output_value',
            'sub_segments', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class SegmentSchedulingDetailListSerializer(serializers.ModelSerializer):
    """分段调度详情列表序列化器"""
    
    class Meta:
        model = SegmentSchedulingDetail
        fields = [
            'id', 'segment_id', 'segment_type', 'mold_position_id',
            'mold_position_description', 'scheduled_start_time',
            'scheduled_finish_time', 'delay_days', 'is_on_time',
            'segment_length', 'segment_width', 'segment_weight',
            'building_period', 'output_value', 'created_at'
        ]


class AbnormalSegmentSerializer(serializers.ModelSerializer):
    """异常分段序列化器"""
    
    class Meta:
        model = AbnormalSegment
        fields = [
            'id', 'scheduling_result', 'segment_id', 'segment_type',
            'failure_reason', 'failure_details', 'segment_length',
            'segment_width', 'segment_weight', 'earliest_start',
            'latest_start', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class AbnormalSegmentListSerializer(serializers.ModelSerializer):
    """异常分段列表序列化器"""
    
    class Meta:
        model = AbnormalSegment
        fields = [
            'id', 'segment_id', 'segment_type', 'failure_reason',
            'failure_details', 'segment_length', 'segment_width',
            'segment_weight', 'earliest_start', 'latest_start',
            'created_at'
        ]


class MoldPositionUtilizationSerializer(serializers.ModelSerializer):
    """胎位利用率序列化器"""
    
    class Meta:
        model = MoldPositionUtilization
        fields = [
            'id', 'scheduling_result', 'mold_position_id',
            'mold_position_description', 'total_segments_assigned',
            'total_processing_time', 'total_output_value',
            'first_start_time', 'last_finish_time', 'idle_time',
            'average_processing_time', 'value_per_day',
            'utilization_rate', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class MoldPositionUtilizationListSerializer(serializers.ModelSerializer):
    """胎位利用率列表序列化器"""
    
    class Meta:
        model = MoldPositionUtilization
        fields = [
            'id', 'mold_position_id', 'mold_position_description',
            'total_segments_assigned', 'total_processing_time',
            'total_output_value', 'first_start_time', 'last_finish_time',
            'idle_time', 'average_processing_time', 'value_per_day',
            'utilization_rate', 'created_at'
        ]


class SchedulingSummarySerializer(serializers.ModelSerializer):
    """调度汇总序列化器"""
    
    class Meta:
        model = SchedulingSummary
        fields = [
            'id', 'scheduling_result', 'total_makespan',
            'average_processing_time', 'total_output_value',
            'overall_efficiency', 'resource_utilization_rate',
            'load_balance_index', 'on_time_completion_rate',
            'average_delay_days', 'constraint_violation_count',
            'constraint_satisfaction_rate', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class SchedulingSummaryListSerializer(serializers.ModelSerializer):
    """调度汇总列表序列化器"""
    
    class Meta:
        model = SchedulingSummary
        fields = [
            'id', 'total_makespan', 'average_processing_time',
            'total_output_value', 'overall_efficiency',
            'resource_utilization_rate', 'load_balance_index',
            'on_time_completion_rate', 'average_delay_days',
            'constraint_violation_count', 'constraint_satisfaction_rate',
            'created_at'
        ]
