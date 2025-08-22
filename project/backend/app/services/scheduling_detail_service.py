from django.utils import timezone
from django.db import transaction
from ..models.scheduling_result import (
    SchedulingResult, SegmentSchedulingDetail, AbnormalSegment, 
    MoldPositionUtilization, SchedulingSummary
)
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class SchedulingDetailService:
    """调度详情服务类 - 处理display_results()输出的详细信息保存"""
    
    def __init__(self, scheduling_result_id):
        """
        初始化服务
        
        Args:
            scheduling_result_id: SchedulingResult的ID
        """
        self.scheduling_result_id = scheduling_result_id
        self.scheduling_result = None
        self.segments_data = []
        self.abnormal_segments_data = []
        self.position_utilizations = {}
        
    def load_scheduling_result(self):
        """加载调度结果记录"""
        try:
            self.scheduling_result = SchedulingResult.objects.get(id=self.scheduling_result_id)
            return True
        except SchedulingResult.DoesNotExist:
            logger.error(f"调度结果记录不存在: {self.scheduling_result_id}")
            return False
    
    def parse_display_results(self, scheduled_segments, abnormal_segments, mold_positions):
        """
        解析display_results()的输出信息
        
        Args:
            scheduled_segments: 已调度的分段列表
            abnormal_segments: 异常分段列表
            mold_positions: 胎位列表
        """
        try:
            # 解析已调度的分段
            for segment in scheduled_segments:
                if hasattr(segment, 'mold_position') and segment.mold_position:
                    segment_data = self._parse_segment_data(segment)
                    if segment_data: # Only append if parsing was successful
                        self.segments_data.append(segment_data)
                    
                    # 统计胎位利用率
                    self._update_position_utilization(segment)
            
            # 解析异常分段
            for segment in abnormal_segments:
                abnormal_data = self._parse_abnormal_segment_data(segment)
                self.abnormal_segments_data.append(abnormal_data)
                
            # 计算胎位利用率
            self._calculate_position_utilizations(mold_positions)
            
            return True
            
        except Exception as e:
            logger.error(f"解析display_results失败: {e}")
            return False
    
    def _parse_segment_data(self, segment):
        """解析单个分段数据"""
        try:
            # 添加调试信息
            print(f"🔍 解析分段: {getattr(segment, 'id', 'Unknown')}")
            print(f"   - mold_position: {getattr(segment, 'mold_position', None)}")
            print(f"   - scheduled_start: {getattr(segment, 'scheduled_start', None)}")
            print(f"   - scheduled_finish: {getattr(segment, 'scheduled_finish', None)}")
            
            # 判断是否为组合分段
            is_combined = hasattr(segment, 'segments') and segment.segments
            
            # 获取胎位信息，尝试多种可能的字段名
            mold_position = getattr(segment, 'mold_position', None)
            if mold_position:
                position_id = (getattr(mold_position, 'position_id', None) or 
                             getattr(mold_position, 'id', None) or 
                             getattr(mold_position, 'position_ID', None) or 
                             str(getattr(mold_position, 'id', 'Unknown')))
                
                position_description = (getattr(mold_position, 'description', None) or 
                                     getattr(mold_position, 'name', None) or 
                                     str(position_id))
            else:
                position_id = 'Unknown'
                position_description = 'Unknown'
            
            # 处理时间字段，确保是datetime类型
            scheduled_start = getattr(segment, 'scheduled_start', None)
            scheduled_finish = getattr(segment, 'scheduled_finish', None)
            
            # 如果时间字段是字符串，尝试转换
            if isinstance(scheduled_start, str):
                try:
                    from datetime import datetime
                    scheduled_start = datetime.fromisoformat(scheduled_start.replace('Z', '+00:00'))
                except:
                    scheduled_start = None
                    
            if isinstance(scheduled_finish, str):
                try:
                    from datetime import datetime
                    scheduled_finish = datetime.fromisoformat(scheduled_finish.replace('Z', '+00:00'))
                except:
                    scheduled_finish = None
            
            # 处理时区问题：将naive datetime转换为aware datetime
            if scheduled_start and scheduled_start.tzinfo is None:
                try:
                    from django.utils import timezone
                    scheduled_start = timezone.make_aware(scheduled_start)
                    print(f"✅ 转换开始时间为aware datetime: {scheduled_start}")
                except Exception as e:
                    print(f"⚠️ 转换开始时间时区失败: {e}")
                    
            if scheduled_finish and scheduled_finish.tzinfo is None:
                try:
                    from django.utils import timezone
                    scheduled_finish = timezone.make_aware(scheduled_finish)
                    print(f"✅ 转换完成时间为aware datetime: {scheduled_finish}")
                except Exception as e:
                    print(f"⚠️ 转换完成时间时区失败: {e}")
            
            segment_data = {
                'segment_id': str(getattr(segment, 'id', 'Unknown')),
                'segment_type': 'combined' if is_combined else 'normal',
                'mold_position_id': str(position_id),
                'mold_position_description': str(position_description),
                'scheduled_start_time': scheduled_start,
                'scheduled_finish_time': scheduled_finish,
                'delay_days': int(getattr(segment, 'delay', 0)),
                'is_on_time': bool(getattr(segment, 'delay', 0) <= 0),
                'segment_length': float(getattr(segment, 'length', 0)) if getattr(segment, 'length', None) is not None else None,
                'segment_width': float(getattr(segment, 'width', 0)) if getattr(segment, 'width', None) is not None else None,
                'segment_weight': float(getattr(segment, 'weight', 0)) if getattr(segment, 'weight', None) is not None else None,
                'building_period': int(getattr(segment, 'building_period', 0)) if getattr(segment, 'building_period', None) is not None else None,
                'output_value': float(getattr(segment, 'output_value', 0)) if getattr(segment, 'output_value', None) is not None else None,
            }
            
            # 处理组合分段
            if is_combined:
                segment_data['sub_segments'] = [
                    {
                        'id': str(sub_seg.id),
                        'delay': int(getattr(sub_seg, 'delay', 0))
                    } for sub_seg in segment.segments
                ]
            
            print(f"✅ 分段解析成功: {segment_data['segment_id']}")
            return segment_data
            
        except Exception as e:
            print(f"❌ 解析分段数据失败: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _parse_abnormal_segment_data(self, segment):
        """解析异常分段数据"""
        try:
            return {
                'segment_id': getattr(segment, 'id', ''),
                'segment_type': getattr(segment, 'segment_type', ''),
                'failure_reason': 'no_suitable_position',  # 默认原因
                'failure_details': '无法找到合适的胎位',
                'segment_length': getattr(segment, 'length', None),
                'segment_width': getattr(segment, 'width', None),
                'segment_weight': getattr(segment, 'weight', None),
                'earliest_start': getattr(segment, 'earliest_start', None),
                'latest_start': getattr(segment, 'latest_start', None),
            }
        except Exception as e:
            logger.error(f"解析异常分段数据失败: {e}")
            return None
    
    def _update_position_utilization(self, segment):
        """更新胎位利用率统计"""
        try:
            # 获取胎位ID，尝试多种可能的字段名
            mold_position = getattr(segment, 'mold_position', None)
            if mold_position:
                position_id = (getattr(mold_position, 'position_id', None) or 
                             getattr(mold_position, 'id', None) or 
                             getattr(mold_position, 'position_ID', None) or 
                             str(getattr(mold_position, 'id', 'Unknown')))
                
                position_description = (getattr(mold_position, 'description', None) or 
                                     getattr(mold_position, 'name', None) or 
                                     str(position_id))
            else:
                position_id = 'Unknown'
                position_description = 'Unknown'
            
            if position_id not in self.position_utilizations:
                self.position_utilizations[position_id] = {
                    'mold_position_id': str(position_id),
                    'mold_position_description': str(position_description),
                    'total_segments_assigned': 0,
                    'total_processing_time': 0,
                    'total_output_value': 0.0,
                    'first_start_time': None,
                    'last_finish_time': None,
                }
            
            # 更新统计信息
            util = self.position_utilizations[position_id]
            util['total_segments_assigned'] += 1
            util['total_processing_time'] += int(getattr(segment, 'building_period', 0))
            util['total_output_value'] += float(getattr(segment, 'output_value', 0.0))
            
            # 更新时间范围
            scheduled_start = getattr(segment, 'scheduled_start', None)
            scheduled_finish = getattr(segment, 'scheduled_finish', None)
            
            # 处理时区问题：将naive datetime转换为aware datetime
            if scheduled_start and scheduled_start.tzinfo is None:
                try:
                    from django.utils import timezone
                    scheduled_start = timezone.make_aware(scheduled_start)
                except Exception as e:
                    print(f"⚠️ 转换开始时间时区失败: {e}")
                    
            if scheduled_finish and scheduled_finish.tzinfo is None:
                try:
                    from django.utils import timezone
                    scheduled_finish = timezone.make_aware(scheduled_finish)
                except Exception as e:
                    print(f"⚠️ 转换完成时间时区失败: {e}")
            
            if scheduled_start:
                if util['first_start_time'] is None or scheduled_start < util['first_start_time']:
                    util['first_start_time'] = scheduled_start
                if util['last_finish_time'] is None or scheduled_finish > util['last_finish_time']:
                    util['last_finish_time'] = scheduled_finish
                    
            print(f"📊 更新胎位利用率: {position_id}, 分段数: {util['total_segments_assigned']}")
                    
        except Exception as e:
            print(f"❌ 更新胎位利用率统计失败: {e}")
            import traceback
            traceback.print_exc()
    
    def _calculate_position_utilizations(self, mold_positions):
        """计算胎位利用率指标"""
        try:
            for position_id, util in self.position_utilizations.items():
                if util['first_start_time'] and util['last_finish_time']:
                    total_available_time = (util['last_finish_time'] - util['first_start_time']).days + 1
                    util['idle_time'] = max(0, total_available_time - util['total_processing_time'])
                    
                    if util['total_segments_assigned'] > 0:
                        util['average_processing_time'] = util['total_processing_time'] / util['total_segments_assigned']
                        util['value_per_day'] = util['total_output_value'] / total_available_time
                    else:
                        util['average_processing_time'] = 0.0
                        util['value_per_day'] = 0.0
                        
        except Exception as e:
            logger.error(f"计算胎位利用率指标失败: {e}")
    
    def save_to_database(self):
        """保存所有数据到数据库"""
        if not self.scheduling_result:
            if not self.load_scheduling_result():
                return False
        
        try:
            with transaction.atomic():
                # 保存分段调度详情
                self._save_segment_details()
                
                # 保存异常分段
                self._save_abnormal_segments()
                
                # 保存胎位利用率
                self._save_position_utilizations()
                
                # 保存调度汇总
                self._save_scheduling_summary()
                
                logger.info(f"调度详情已保存到数据库，调度结果ID: {self.scheduling_result_id}")
                return True
                
        except Exception as e:
            logger.error(f"保存调度详情到数据库失败: {e}")
            return False
    
    def _save_segment_details(self):
        """保存分段调度详情"""
        try:
            for segment_data in self.segments_data:
                if segment_data:
                    SegmentSchedulingDetail.objects.create(
                        scheduling_result=self.scheduling_result,
                        **segment_data
                    )
            logger.info(f"已保存 {len(self.segments_data)} 条分段调度详情")
        except Exception as e:
            logger.error(f"保存分段调度详情失败: {e}")
            raise
    
    def _save_abnormal_segments(self):
        """保存异常分段"""
        try:
            for abnormal_data in self.abnormal_segments_data:
                if abnormal_data:
                    AbnormalSegment.objects.create(
                        scheduling_result=self.scheduling_result,
                        **abnormal_data
                    )
            logger.info(f"已保存 {len(self.abnormal_segments_data)} 条异常分段记录")
        except Exception as e:
            logger.error(f"保存异常分段失败: {e}")
            raise
    
    def _save_position_utilizations(self):
        """保存胎位利用率"""
        try:
            for position_id, util_data in self.position_utilizations.items():
                MoldPositionUtilization.objects.create(
                    scheduling_result=self.scheduling_result,
                    **util_data
                )
            logger.info(f"已保存 {len(self.position_utilizations)} 条胎位利用率记录")
        except Exception as e:
            logger.error(f"保存胎位利用率失败: {e}")
            raise
    
    def _save_scheduling_summary(self):
        """保存调度汇总"""
        try:
            # 计算汇总指标
            total_segments = len(self.segments_data)
            abnormal_count = len(self.abnormal_segments_data)
            
            if total_segments > 0:
                # 计算平均加工时间
                total_processing_time = sum(
                    seg.get('building_period', 0) for seg in self.segments_data if seg
                )
                average_processing_time = total_processing_time / total_segments
                
                # 计算按时完工率
                on_time_count = sum(
                    1 for seg in self.segments_data if seg and seg.get('is_on_time', False)
                )
                on_time_completion_rate = (on_time_count / total_segments) * 100
                
                # 计算平均延期天数
                total_delay = sum(
                    seg.get('delay_days', 0) for seg in self.segments_data if seg
                )
                average_delay_days = total_delay / total_segments
                
                # 计算总产值
                total_output_value = sum(
                    seg.get('output_value', 0) for seg in self.segments_data if seg
                )
                
                # 计算负载均衡指数（基于胎位利用率的变异系数）
                utilization_rates = [
                    util.get('utilization_rate', 0) for util in self.position_utilizations.values()
                ]
                if utilization_rates:
                    avg_rate = sum(utilization_rates) / len(utilization_rates)
                    variance = sum((rate - avg_rate) ** 2 for rate in utilization_rates) / len(utilization_rates)
                    load_balance_index = 1 / (1 + (variance ** 0.5))
                else:
                    load_balance_index = 0.0
                
                # 创建汇总记录
                SchedulingSummary.objects.create(
                    scheduling_result=self.scheduling_result,
                    total_makespan=self.scheduling_result.max_makespan,
                    average_processing_time=average_processing_time,
                    total_output_value=total_output_value,
                    overall_efficiency=on_time_completion_rate,
                    resource_utilization_rate=sum(util.get('utilization_rate', 0) for util in self.position_utilizations.values()) / len(self.position_utilizations) if self.position_utilizations else 0,
                    load_balance_index=load_balance_index,
                    on_time_completion_rate=on_time_completion_rate,
                    average_delay_days=average_delay_days,
                    constraint_violation_count=abnormal_count,
                    constraint_satisfaction_rate=((total_segments - abnormal_count) / total_segments) * 100 if total_segments > 0 else 0
                )
                
                logger.info("调度汇总已保存")
                
        except Exception as e:
            logger.error(f"保存调度汇总失败: {e}")
            raise
    
    def get_scheduling_details(self):
        """获取调度详情数据"""
        try:
            return {
                'segment_details': list(SegmentSchedulingDetail.objects.filter(
                    scheduling_result_id=self.scheduling_result_id
                ).values()),
                'abnormal_segment_details': list(AbnormalSegment.objects.filter(
                    scheduling_result_id=self.scheduling_result_id
                ).values()),
                'position_utilizations': list(MoldPositionUtilization.objects.filter(
                    scheduling_result_id=self.scheduling_result_id
                ).values()),
                'summary': SchedulingSummary.objects.filter(
                    scheduling_result_id=self.scheduling_result_id
                ).first()
            }
        except Exception as e:
            logger.error(f"获取调度详情失败: {e}")
            return None


def save_display_results_to_database(scheduling_result_id, scheduled_segments, abnormal_segments, mold_positions):
    """
    便捷函数：将display_results()的输出保存到数据库
    
    Args:
        scheduling_result_id: 调度结果ID
        scheduled_segments: 已调度的分段列表
        abnormal_segments: 异常分段列表
        mold_positions: 胎位列表
    
    Returns:
        bool: 是否保存成功
    """
    service = SchedulingDetailService(scheduling_result_id)
    
    # 解析数据
    if not service.parse_display_results(scheduled_segments, abnormal_segments, mold_positions):
        return False
    
    # 保存到数据库
    return service.save_to_database()
