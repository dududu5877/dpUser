from django.db import models


class MoldPosition(models.Model):
    """胎位信息模型"""
    
    # 基本信息
    id = models.AutoField(primary_key=True)
    first_level_area = models.CharField(max_length=100, verbose_name='一级区域')
    second_level_area = models.CharField(max_length=100, verbose_name='二级区域')
    position_ID = models.CharField(max_length=50, verbose_name='胎位编号')
    description = models.CharField(max_length=200, verbose_name='胎位描述')
    
    # 尺寸信息
    length = models.FloatField(default=0, verbose_name='长度')
    width = models.FloatField(default=0, verbose_name='宽度')
    height = models.FloatField(default=0, verbose_name='高度限制')
    area = models.FloatField(default=0, verbose_name='投影面积')
    
    # 能力信息
    load_capacity = models.FloatField(default=0, verbose_name='起重能力(T)')
    labor_team = models.CharField(max_length=50, verbose_name='劳务队')
    
    # 类型信息
    type = models.CharField(max_length=20, verbose_name='胎位类型', help_text='定置/通用')
    placement_type = models.CharField(max_length=20, default='通用', verbose_name='可放置分段类型')
    designated_segment = models.CharField(max_length=50, null=True, blank=True, verbose_name='指定分段编号')
    
    # 状态信息
    occupied = models.BooleanField(default=False, verbose_name='是否被占用')
    current_segment = models.CharField(max_length=50, null=True, blank=True, verbose_name='当前占用分段')
    last_finish_time = models.DateTimeField(null=True, blank=True, verbose_name='最后计划脱胎日期')
    
    # 记录信息
    record = models.JSONField(default=list, verbose_name='已在该胎位的分段记录')
    left_area = models.JSONField(default=dict, verbose_name='剩余空间记录')
    
    # 时间信息
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'mold_positions'
        verbose_name = '胎位信息'
        verbose_name_plural = '胎位信息'
        ordering = ['position_ID']
    
    def __str__(self):
        return f"{self.description} ({self.position_ID})"
    
    @property
    def is_mobile(self):
        """判断是否为机动胎位"""
        return self.labor_team == "机动"
    
    def is_available(self, start_time, end_time=None):
        """检查胎位在指定时间段内是否可用"""
        if not self.occupied:
            return True
        
        if end_time is None:
            return self.last_finish_time <= start_time
        
        # 这里可以添加更复杂的时间段检查逻辑
        return self.last_finish_time <= start_time 