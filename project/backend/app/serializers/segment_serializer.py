from rest_framework import serializers
from ..models import Segment


class SegmentSerializer(serializers.ModelSerializer):
    """分段信息序列化器"""
    
    delay = serializers.ReadOnlyField(help_text='延期天数')
    is_fixed = serializers.ReadOnlyField(help_text='是否为定置分段')
    
    class Meta:
        model = Segment
        fields = [
            'id', 'ship_number', 'block_number', 'shape', 'type',
            'length', 'width', 'height', 'weight', 'area',
            'base_start', 'building_period', 'earliest_start', 'latest_start',
            'scheduled_start', 'scheduled_finish', 'mold_position',
            'output_value', 'is_combined', 'combined_segments', 'paired_segment',
            'placement_type', 'arranged', 'delay', 'is_fixed',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'delay', 'is_fixed']


class SegmentListSerializer(serializers.ModelSerializer):
    """分段信息列表序列化器（简化版）"""
    
    delay = serializers.ReadOnlyField()
    is_fixed = serializers.ReadOnlyField()
    mold_position_description = serializers.CharField(source='mold_position.description', read_only=True)
    
    class Meta:
        model = Segment
        fields = [
            'id', 'ship_number', 'block_number', 'shape', 'type',
            'length', 'width', 'weight', 'area',
            'base_start', 'building_period', 'earliest_start', 'latest_start',
            'scheduled_start', 'scheduled_finish', 'mold_position_description',
            'output_value', 'arranged', 'delay', 'is_fixed'
        ]
        read_only_fields = ['id', 'delay', 'is_fixed', 'mold_position_description']


class SegmentCreateSerializer(serializers.ModelSerializer):
    """分段信息创建序列化器"""
    
    class Meta:
        model = Segment
        fields = [
            'ship_number', 'block_number', 'shape', 'type',
            'length', 'width', 'height', 'weight', 'area',
            'base_start', 'building_period', 'earliest_start', 'latest_start',
            'output_value', 'is_combined', 'combined_segments', 'paired_segment',
            'placement_type'
        ]


class SegmentUpdateSerializer(serializers.ModelSerializer):
    """分段信息更新序列化器"""
    
    class Meta:
        model = Segment
        fields = [
            'scheduled_start', 'scheduled_finish', 'mold_position', 'arranged'
        ] 