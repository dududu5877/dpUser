from django.db import models
from django.utils import timezone


class SchedulingResult(models.Model):
    """调度结果模型"""
    
    # 基本信息
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=200, verbose_name='调度任务名称')
    description = models.TextField(blank=True, verbose_name='任务描述')
    
    # 输入文件 - 修改为可以为空，兼容算法代码
    mold_file = models.ForeignKey('UploadedFile', on_delete=models.SET_NULL, null=True, blank=True, related_name='mold_scheduling_results', verbose_name='胎位信息文件')
    segment_file = models.ForeignKey('UploadedFile', on_delete=models.SET_NULL, null=True, blank=True, related_name='segment_scheduling_results', verbose_name='分段信息文件')
    init_position_file = models.ForeignKey('UploadedFile', on_delete=models.SET_NULL, null=True, blank=True, related_name='init_position_scheduling_results', verbose_name='初始胎位信息文件')
    
    # 调度参数
    algorithm_type = models.CharField(max_length=50, default='SchedulingSystem', verbose_name='算法类型')
    rule = models.CharField(max_length=100, default='responses_area_position and least_area_position', verbose_name='调度规则')
    
    # 结果统计
    total_segments = models.IntegerField(default=0, verbose_name='总分段数')
    scheduled_segments = models.IntegerField(default=0, verbose_name='已调度分段数')
    abnormal_segments = models.IntegerField(default=0, verbose_name='异常分段数')
    max_makespan = models.IntegerField(default=0, verbose_name='最大完工时间')
    max_finish_time = models.DateTimeField(null=True, blank=True, verbose_name='最晚完工时间')
    
    # 结果文件
    result_file = models.FileField(upload_to='scheduling_results/', null=True, blank=True, verbose_name='结果文件')
    result_file_path = models.CharField(max_length=500, null=True, blank=True, verbose_name='结果文件路径')
    
    # 状态信息
    status = models.CharField(max_length=20, default='pending', verbose_name='状态', 
                            choices=[
                                ('pending', '待处理'),
                                ('processing', '处理中'),
                                ('completed', '已完成'),
                                ('failed', '失败')
                            ])
    error_message = models.TextField(blank=True, verbose_name='错误信息')
    
    # 时间信息
    started_at = models.DateTimeField(null=True, blank=True, verbose_name='开始时间')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='完成时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'scheduling_results'
        verbose_name = '调度结果'
        verbose_name_plural = '调度结果'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"
    
    def start_processing(self):
        """开始处理"""
        self.status = 'processing'
        self.started_at = timezone.now()
        self.save()
    
    def complete_processing(self, result_file_path=None, **kwargs):
        """完成处理"""
        self.status = 'completed'
        self.completed_at = timezone.now()
        if result_file_path:
            self.result_file_path = result_file_path
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.save()
    
    def fail_processing(self, error_message):
        """处理失败"""
        self.status = 'failed'
        self.error_message = error_message
        self.completed_at = timezone.now()
        self.save()
    
    @property
    def processing_time(self):
        """计算处理时间"""
        if self.started_at and self.completed_at:
            return self.completed_at - self.started_at
        return None


class SegmentSchedulingDetail(models.Model):
    """分段调度详情模型 - 存储display_results()的详细信息"""
    
    id = models.AutoField(primary_key=True)
    scheduling_result = models.ForeignKey(SchedulingResult, on_delete=models.CASCADE, 
                                       related_name='segment_details', verbose_name='调度结果')
    
    # 分段基本信息
    segment_id = models.CharField(max_length=100, verbose_name='分段ID')
    segment_type = models.CharField(max_length=50, verbose_name='分段类型', 
                                  choices=[
                                      ('normal', '普通分段'),
                                      ('combined', '组合分段')
                                  ])
    
    # 胎位信息
    mold_position_id = models.CharField(max_length=100, verbose_name='胎位ID')
    mold_position_description = models.CharField(max_length=200, verbose_name='胎位描述')
    
    # 时间信息
    scheduled_start_time = models.DateTimeField(verbose_name='上胎时间')
    scheduled_finish_time = models.DateTimeField(verbose_name='下胎时间')
    
    # 延期信息
    delay_days = models.IntegerField(default=0, verbose_name='延期天数')
    is_on_time = models.BooleanField(default=True, verbose_name='是否按时完工')
    
    # 组合分段信息（如果是组合分段）
    parent_segment_id = models.CharField(max_length=100, null=True, blank=True, verbose_name='父分段ID')
    sub_segments = models.JSONField(null=True, blank=True, verbose_name='子分段信息')
    
    # 其他属性
    segment_length = models.FloatField(null=True, blank=True, verbose_name='分段长度')
    segment_width = models.FloatField(null=True, blank=True, verbose_name='分段宽度')
    segment_weight = models.FloatField(null=True, blank=True, verbose_name='分段重量')
    building_period = models.IntegerField(null=True, blank=True, verbose_name='建造周期')
    output_value = models.FloatField(null=True, blank=True, verbose_name='产值')
    
    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'segment_scheduling_details'
        verbose_name = '分段调度详情'
        verbose_name_plural = '分段调度详情'
        ordering = ['scheduling_result', 'scheduled_start_time']
        indexes = [
            models.Index(fields=['scheduling_result', 'segment_id']),
            models.Index(fields=['mold_position_id']),
            models.Index(fields=['scheduled_start_time']),
        ]
    
    def __str__(self):
        return f"分段{self.segment_id} - 胎位{self.mold_position_id}"
    
    @property
    def processing_duration(self):
        """计算加工持续时间（天数）"""
        if self.scheduled_start_time and self.scheduled_finish_time:
            return (self.scheduled_finish_time - self.scheduled_start_time).days + 1
        return 0


class AbnormalSegment(models.Model):
    """异常分段模型 - 存储无法调度的分段信息"""
    
    id = models.AutoField(primary_key=True)
    scheduling_result = models.ForeignKey(SchedulingResult, on_delete=models.CASCADE, 
                                       related_name='abnormal_segment_details', verbose_name='调度结果')
    
    # 分段基本信息
    segment_id = models.CharField(max_length=100, verbose_name='分段ID')
    segment_type = models.CharField(max_length=50, verbose_name='分段类型')
    
    # 异常原因分析
    failure_reason = models.CharField(max_length=200, verbose_name='失败原因', 
                                    choices=[
                                        ('no_suitable_position', '无合适胎位'),
                                        ('constraint_violation', '约束违反'),
                                        ('resource_insufficient', '资源不足'),
                                        ('time_conflict', '时间冲突'),
                                        ('other', '其他原因')
                                    ])
    failure_details = models.TextField(blank=True, verbose_name='失败详情')
    
    # 分段属性（用于分析）
    segment_length = models.FloatField(null=True, blank=True, verbose_name='分段长度')
    segment_width = models.FloatField(null=True, blank=True, verbose_name='分段宽度')
    segment_weight = models.FloatField(null=True, blank=True, verbose_name='分段重量')
    earliest_start = models.DateTimeField(null=True, blank=True, verbose_name='最早开始时间')
    latest_start = models.DateTimeField(null=True, blank=True, verbose_name='最晚开始时间')
    
    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'abnormal_segments'
        verbose_name = '异常分段'
        verbose_name_plural = '异常分段'
        ordering = ['scheduling_result', 'segment_id']
        indexes = [
            models.Index(fields=['scheduling_result', 'failure_reason']),
            models.Index(fields=['segment_id']),
        ]
    
    def __str__(self):
        return f"异常分段{self.segment_id} - {self.get_failure_reason_display()}"


class MoldPositionUtilization(models.Model):
    """胎位利用率模型 - 存储每个胎位的使用情况"""
    
    id = models.AutoField(primary_key=True)
    scheduling_result = models.ForeignKey(SchedulingResult, on_delete=models.CASCADE, 
                                       related_name='position_utilizations', verbose_name='调度结果')
    
    # 胎位信息
    mold_position_id = models.CharField(max_length=100, verbose_name='胎位ID')
    mold_position_description = models.CharField(max_length=200, verbose_name='胎位描述')
    
    # 利用率统计
    total_segments_assigned = models.IntegerField(default=0, verbose_name='分配分段总数')
    total_processing_time = models.IntegerField(default=0, verbose_name='总加工时间(天)')
    total_output_value = models.FloatField(default=0.0, verbose_name='总产值')
    
    # 时间利用率
    first_start_time = models.DateTimeField(null=True, blank=True, verbose_name='首次开始时间')
    last_finish_time = models.DateTimeField(null=True, blank=True, verbose_name='最后完成时间')
    idle_time = models.IntegerField(default=0, verbose_name='空闲时间(天)')
    
    # 效率指标
    average_processing_time = models.FloatField(default=0.0, verbose_name='平均加工时间')
    value_per_day = models.FloatField(default=0.0, verbose_name='日均产值')
    
    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'mold_position_utilizations'
        verbose_name = '胎位利用率'
        verbose_name_plural = '胎位利用率'
        ordering = ['scheduling_result', 'mold_position_id']
        indexes = [
            models.Index(fields=['scheduling_result', 'mold_position_id']),
            models.Index(fields=['total_output_value']),
        ]
    
    def __str__(self):
        return f"胎位{self.mold_position_id}利用率统计"
    
    @property
    def utilization_rate(self):
        """计算胎位利用率"""
        if self.total_processing_time > 0:
            total_available_time = (self.last_finish_time - self.first_start_time).days + 1
            return (self.total_processing_time / total_available_time) * 100
        return 0.0


class SchedulingSummary(models.Model):
    """调度汇总模型 - 存储整体调度效果统计"""
    
    id = models.AutoField(primary_key=True)
    scheduling_result = models.ForeignKey(SchedulingResult, on_delete=models.CASCADE, 
                                       related_name='summary', verbose_name='调度结果')
    
    # 整体统计
    total_makespan = models.IntegerField(verbose_name='总完工时间(天)')
    average_processing_time = models.FloatField(verbose_name='平均加工时间(天)')
    total_output_value = models.FloatField(verbose_name='总产值')
    
    # 效率指标
    overall_efficiency = models.FloatField(verbose_name='整体效率')
    resource_utilization_rate = models.FloatField(verbose_name='资源利用率')
    load_balance_index = models.FloatField(verbose_name='负载均衡指数')
    
    # 质量指标
    on_time_completion_rate = models.FloatField(verbose_name='按时完工率')
    average_delay_days = models.FloatField(verbose_name='平均延期天数')
    
    # 约束满足情况
    constraint_violation_count = models.IntegerField(default=0, verbose_name='约束违反次数')
    constraint_satisfaction_rate = models.FloatField(verbose_name='约束满足率')
    
    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'scheduling_summaries'
        verbose_name = '调度汇总'
        verbose_name_plural = '调度汇总'
        ordering = ['scheduling_result']
    
    def __str__(self):
        return f"调度汇总 - {self.scheduling_result.name}" 