from rest_framework import serializers
from ..models import MoldPosition


class MoldPositionSerializer(serializers.ModelSerializer):
    """胎位信息序列化器"""
    
    is_mobile = serializers.ReadOnlyField(help_text='是否为机动胎位')
    
    class Meta:
        model = MoldPosition
        fields = [
            'id', 'first_level_area', 'second_level_area', 'position_ID', 'description',
            'length', 'width', 'height', 'area', 'load_capacity', 'labor_team',
            'type', 'placement_type', 'designated_segment',
            'occupied', 'current_segment', 'last_finish_time',
            'record', 'left_area', 'is_mobile',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'is_mobile']


class MoldPositionListSerializer(serializers.ModelSerializer):
    """胎位信息列表序列化器（简化版）"""
    
    is_mobile = serializers.ReadOnlyField()
    
    class Meta:
        model = MoldPosition
        fields = [
            'id', 'position_ID', 'description', 'first_level_area', 'second_level_area',
            'length', 'width', 'area', 'load_capacity', 'labor_team',
            'type', 'placement_type', 'occupied', 'current_segment', 'is_mobile'
        ]
        read_only_fields = ['id', 'is_mobile']


class MoldPositionCreateSerializer(serializers.ModelSerializer):
    """胎位信息创建序列化器"""
    
    class Meta:
        model = MoldPosition
        fields = [
            'first_level_area', 'second_level_area', 'position_ID', 'description',
            'length', 'width', 'height', 'load_capacity', 'labor_team',
            'type', 'placement_type', 'designated_segment'
        ]


class MoldPositionUpdateSerializer(serializers.ModelSerializer):
    """胎位信息更新序列化器"""
    
    class Meta:
        model = MoldPosition
        fields = [
            'occupied', 'current_segment', 'last_finish_time', 'record', 'left_area'
        ] 