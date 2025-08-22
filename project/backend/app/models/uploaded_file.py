from django.db import models
from django.utils import timezone
import os


class UploadedFile(models.Model):
    """上传文件模型"""
    
    # 基本信息
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=200, verbose_name='文件名')
    original_name = models.CharField(max_length=200, verbose_name='原始文件名')
    file_type = models.CharField(max_length=20, verbose_name='文件类型', 
                               choices=[
                                   ('mold', '胎位信息'),
                                   ('segment', '分段信息'),
                                   ('init_position', '初始胎位信息'),
                                   ('other', '其他')
                               ])
    
    # 文件信息
    file = models.FileField(upload_to='uploads/', verbose_name='文件')
    file_size = models.BigIntegerField(default=0, verbose_name='文件大小(字节)')
    file_path = models.CharField(max_length=500, verbose_name='文件路径')
    
    # 处理信息
    is_processed = models.BooleanField(default=False, verbose_name='是否已处理')
    processing_status = models.CharField(max_length=20, default='pending', verbose_name='处理状态',
                                       choices=[
                                           ('pending', '待处理'),
                                           ('processing', '处理中'),
                                           ('completed', '已完成'),
                                           ('failed', '失败')
                                       ])
    error_message = models.TextField(blank=True, verbose_name='错误信息')
    
    # 数据统计
    total_records = models.IntegerField(default=0, verbose_name='总记录数')
    valid_records = models.IntegerField(default=0, verbose_name='有效记录数')
    invalid_records = models.IntegerField(default=0, verbose_name='无效记录数')
    
    # 时间信息
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name='上传时间')
    processed_at = models.DateTimeField(null=True, blank=True, verbose_name='处理时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'uploaded_files'
        verbose_name = '上传文件'
        verbose_name_plural = '上传文件'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.original_name} ({self.get_file_type_display()})"
    
    def save(self, *args, **kwargs):
        """保存时自动计算文件大小"""
        if self.file and not self.file_size:
            self.file_size = self.file.size
        # 移除自动设置file_path的逻辑，让外部代码手动控制
        super().save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        """删除时同时删除物理文件"""
        if self.file and os.path.exists(self.file.path):
            os.remove(self.file.path)
        super().delete(*args, **kwargs)
    
    @property
    def file_size_mb(self):
        """文件大小(MB)"""
        return round(self.file_size / (1024 * 1024), 2)
    
    @property
    def file_extension(self):
        """文件扩展名"""
        return os.path.splitext(self.original_name)[1].lower()
    
    def mark_as_processed(self, **kwargs):
        """标记为已处理"""
        self.is_processed = True
        self.processing_status = 'completed'
        self.processed_at = timezone.now()
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.save()
    
    def mark_as_failed(self, error_message):
        """标记为处理失败"""
        self.processing_status = 'failed'
        self.error_message = error_message
        self.processed_at = timezone.now()
        self.save() 