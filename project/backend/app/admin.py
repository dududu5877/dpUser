from django.contrib import admin
from .models import Segment, MoldPosition, SchedulingResult, UploadedFile


@admin.register(Segment)
class SegmentAdmin(admin.ModelAdmin):
    """分段信息管理"""
    list_display = ['id', 'ship_number', 'block_number', 'shape', 'type', 'length', 'width', 'weight', 'base_start', 'arranged']
    list_filter = ['shape', 'type', 'arranged', 'ship_number']
    search_fields = ['ship_number', 'block_number', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at', 'delay', 'is_fixed']
    ordering = ['base_start']
    
    fieldsets = (
        ('基本信息', {
            'fields': ('ship_number', 'block_number', 'shape', 'type')
        }),
        ('尺寸信息', {
            'fields': ('length', 'width', 'height', 'weight', 'area')
        }),
        ('时间信息', {
            'fields': ('base_start', 'building_period', 'earliest_start', 'latest_start')
        }),
        ('调度信息', {
            'fields': ('scheduled_start', 'scheduled_finish', 'mold_position', 'arranged')
        }),
        ('其他信息', {
            'fields': ('output_value', 'is_combined', 'combined_segments', 'paired_segment', 'placement_type')
        }),
        ('系统信息', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(MoldPosition)
class MoldPositionAdmin(admin.ModelAdmin):
    """胎位信息管理"""
    list_display = ['id', 'position_ID', 'description', 'first_level_area', 'second_level_area', 'length', 'width', 'load_capacity', 'labor_team', 'occupied']
    list_filter = ['type', 'placement_type', 'occupied', 'labor_team', 'first_level_area']
    search_fields = ['position_ID', 'description', 'first_level_area', 'second_level_area']
    readonly_fields = ['id', 'created_at', 'updated_at', 'is_mobile', 'area']
    ordering = ['position_ID']
    
    fieldsets = (
        ('基本信息', {
            'fields': ('position_ID', 'description', 'first_level_area', 'second_level_area')
        }),
        ('尺寸信息', {
            'fields': ('length', 'width', 'height', 'area')
        }),
        ('能力信息', {
            'fields': ('load_capacity', 'labor_team')
        }),
        ('类型信息', {
            'fields': ('type', 'placement_type', 'designated_segment')
        }),
        ('状态信息', {
            'fields': ('occupied', 'current_segment', 'last_finish_time')
        }),
        ('记录信息', {
            'fields': ('record', 'left_area'),
            'classes': ('collapse',)
        }),
        ('系统信息', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(SchedulingResult)
class SchedulingResultAdmin(admin.ModelAdmin):
    """调度结果管理"""
    list_display = ['id', 'name', 'algorithm_type', 'status', 'total_segments', 'scheduled_segments', 'abnormal_segments', 'created_at']
    list_filter = ['status', 'algorithm_type', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at', 'processing_time']
    ordering = ['-created_at']
    
    fieldsets = (
        ('任务信息', {
            'fields': ('name', 'description', 'algorithm_type', 'rule')
        }),
        ('输入文件', {
            'fields': ('mold_file', 'segment_file', 'init_position_file')
        }),
        ('结果统计', {
            'fields': ('total_segments', 'scheduled_segments', 'abnormal_segments', 'max_makespan', 'max_finish_time')
        }),
        ('结果文件', {
            'fields': ('result_file', 'result_file_path')
        }),
        ('状态信息', {
            'fields': ('status', 'error_message', 'started_at', 'completed_at')
        }),
        ('系统信息', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(UploadedFile)
class UploadedFileAdmin(admin.ModelAdmin):
    """上传文件管理"""
    list_display = ['id', 'original_name', 'file_type', 'file_size_mb', 'processing_status', 'uploaded_at']
    list_filter = ['file_type', 'processing_status', 'uploaded_at']
    search_fields = ['original_name', 'name']
    readonly_fields = ['id', 'uploaded_at', 'processed_at', 'updated_at', 'file_size_mb', 'file_extension']
    ordering = ['-uploaded_at']
    
    fieldsets = (
        ('文件信息', {
            'fields': ('original_name', 'file_type', 'file', 'file_size', 'file_path')
        }),
        ('处理信息', {
            'fields': ('is_processed', 'processing_status', 'error_message')
        }),
        ('数据统计', {
            'fields': ('total_records', 'valid_records', 'invalid_records')
        }),
        ('时间信息', {
            'fields': ('uploaded_at', 'processed_at', 'updated_at')
        }),
        ('系统信息', {
            'fields': ('id',),
            'classes': ('collapse',)
        }),
    ) 