from django.db import models
from django.utils import timezone


class Segment(models.Model):
    """分段信息模型"""
    
    # 基本信息
    id = models.AutoField(primary_key=True)
    ship_number = models.CharField(max_length=50, verbose_name='船号')
    block_number = models.CharField(max_length=50, verbose_name='分段号')
    shape = models.CharField(max_length=20, verbose_name='分段类型', help_text='平直/曲面')
    type = models.CharField(max_length=20, verbose_name='分段类型', help_text='定置/通用')
    
    # 尺寸信息
    length = models.FloatField(default=0, verbose_name='长度')
    width = models.FloatField(default=0, verbose_name='宽度')
    height = models.FloatField(default=0, verbose_name='高度')
    weight = models.FloatField(default=0, verbose_name='重量')
    area = models.FloatField(default=0, verbose_name='投影面积')
    
    # 时间信息
    base_start = models.DateTimeField(verbose_name='上胎基准日期')
    building_period = models.IntegerField(default=0, verbose_name='建造周期(天)')
    earliest_start = models.DateTimeField(verbose_name='最早开工时间')
    latest_start = models.DateTimeField(verbose_name='最晚开工时间')
    
    # 调度信息
    scheduled_start = models.DateTimeField(null=True, blank=True, verbose_name='实际上胎时间')
    scheduled_finish = models.DateTimeField(null=True, blank=True, verbose_name='实际下胎时间')
    mold_position = models.ForeignKey('MoldPosition', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='分配的胎位')
    
    # 其他信息
    output_value = models.FloatField(default=0, verbose_name='分段产出值')
    is_combined = models.BooleanField(default=False, verbose_name='是否组合分段')
    combined_segments = models.CharField(max_length=200, null=True, blank=True, verbose_name='组合分段')
    paired_segment = models.CharField(max_length=200, null=True, blank=True, verbose_name='成对分段')
    placement_type = models.CharField(max_length=20, null=True, blank=True, verbose_name='可放置分段类型')
    
    # 状态信息
    arranged = models.BooleanField(default=False, verbose_name='是否已安排')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'segments'
        verbose_name = '分段信息'
        verbose_name_plural = '分段信息'
        ordering = ['base_start']
    
    def __str__(self):
        return f"{self.ship_number}-{self.block_number}"
    
    @property
    def delay(self):
        """计算延期天数"""
        if self.scheduled_start and self.latest_start:
            return (self.scheduled_start - self.latest_start).days
        return 0
    
    @property
    def is_fixed(self):
        """判断是否为定置分段"""
        return self.block_number in ["110", "111"] 