from rest_framework import serializers
from ..models import UploadedFile


class UploadedFileSerializer(serializers.ModelSerializer):
    """上传文件序列化器"""
    
    file_size_mb = serializers.ReadOnlyField(help_text='文件大小(MB)')
    file_extension = serializers.ReadOnlyField(help_text='文件扩展名')
    
    class Meta:
        model = UploadedFile
        fields = [
            'id', 'name', 'original_name', 'file_type',
            'file', 'file_size', 'file_size_mb', 'file_path', 'file_extension',
            'is_processed', 'processing_status', 'error_message',
            'total_records', 'valid_records', 'invalid_records',
            'uploaded_at', 'processed_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'file_size', 'file_size_mb', 'file_path', 'file_extension',
            'uploaded_at', 'processed_at', 'updated_at'
        ]


class UploadedFileListSerializer(serializers.ModelSerializer):
    """上传文件列表序列化器（简化版）"""
    
    file_size_mb = serializers.ReadOnlyField()
    file_extension = serializers.ReadOnlyField()
    processing_status_display = serializers.CharField(source='get_processing_status_display', read_only=True)
    
    class Meta:
        model = UploadedFile
        fields = [
            'id', 'original_name', 'file_type', 'file_size_mb', 'file_extension',
            'is_processed', 'processing_status', 'processing_status_display',
            'total_records', 'valid_records', 'invalid_records',
            'uploaded_at'
        ]
        read_only_fields = [
            'id', 'file_size_mb', 'file_extension', 'processing_status_display',
            'uploaded_at'
        ]


class UploadedFileCreateSerializer(serializers.ModelSerializer):
    """上传文件创建序列化器"""
    
    class Meta:
        model = UploadedFile
        fields = ['file', 'file_type']
    
    def validate_file(self, value):
        """验证文件"""
        # 检查文件大小（50MB限制）
        if value.size > 50 * 1024 * 1024:
            raise serializers.ValidationError("文件大小不能超过50MB")
        
        # 检查文件扩展名
        allowed_extensions = ['.xlsx', '.xls', '.csv']
        import os
        ext = os.path.splitext(value.name)[1].lower()
        if ext not in allowed_extensions:
            raise serializers.ValidationError(f"只支持以下文件格式: {', '.join(allowed_extensions)}")
        
        return value
    
    def create(self, validated_data):
        """创建时设置文件名"""
        file_obj = validated_data['file']
        validated_data['name'] = file_obj.name
        validated_data['original_name'] = file_obj.name
        return super().create(validated_data) 