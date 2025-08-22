import os
import json
from django.http import JsonResponse, FileResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator
from django.db.models import Q
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

from ..models import Segment, MoldPosition, SchedulingResult, UploadedFile
from ..serializers import (
    SegmentSerializer, SegmentListSerializer,
    MoldPositionSerializer, MoldPositionListSerializer,
    SchedulingResultSerializer, SchedulingResultListSerializer,
    UploadedFileSerializer, UploadedFileListSerializer
)
from ..tasks.algorithm_service import (
    run_segment_scheduling, 
    process_uploaded_file, 
    get_scheduling_statistics,
    get_algorithm_info,
    AlgorithmService
)


@api_view(['POST'])
@permission_classes([AllowAny])
def schedule_segments(request):
    """
    接收Excel文件并运行调度算法
    """
    try:
        # 获取请求参数
        name = request.data.get('name', '调度任务')
        description = request.data.get('description', '')
        algorithm_type = request.data.get('algorithm_type', 'SchedulingSystem')
        rule = request.data.get('rule', 'responses_area_position and least_area_position')
        
        # 获取算法特定参数
        dqn_params = request.data.get('dqn_params', None)
        custom_params = request.data.get('custom_params', None)
        
        # 获取文件
        mold_file = request.FILES.get('mold')
        segment_file = request.FILES.get('segment')
        init_position_file = request.FILES.get('init_position')
        
        if not mold_file or not segment_file:
            return Response({
                'success': False,
                'message': '胎位信息文件和分段信息文件是必需的'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 创建上传文件记录
        mold_upload = UploadedFile.objects.create(
            file=mold_file,
            file_type='mold',
            original_name=mold_file.name
        )
        
        segment_upload = UploadedFile.objects.create(
            file=segment_file,
            file_type='segment',
            original_name=segment_file.name
        )
        
        init_position_upload = None
        if init_position_file:
            init_position_upload = UploadedFile.objects.create(
                file=init_position_file,
                file_type='init_position',
                original_name=init_position_file.name
            )
        
        # 创建调度结果记录
        scheduling_result = SchedulingResult.objects.create(
            name=name,
            description=description,
            mold_file=mold_upload,
            segment_file=segment_upload,
            init_position_file=init_position_upload,
            algorithm_type=algorithm_type,
            rule=rule
        )
        
        # 异步处理文件
        try:
            process_uploaded_file(mold_upload)
            process_uploaded_file(segment_upload)
            if init_position_upload:
                process_uploaded_file(init_position_upload)
        except Exception as e:
            return Response({
                'success': False,
                'message': f'文件处理失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # 运行调度算法
        try:
            # 根据算法类型选择不同的执行方法
            algorithm_service = AlgorithmService()
            
            if algorithm_type.lower() in ['enhanced', 'dqn']:
                result = algorithm_service.run_enhanced_scheduling(scheduling_result, dqn_params)
            elif algorithm_type.lower() == 'custom':
                result = algorithm_service.run_custom_scheduling(scheduling_result, custom_params)
            else:
                result = algorithm_service.run_basic_scheduling(scheduling_result)
            
            result['scheduling_id'] = scheduling_result.id
            
            return Response({
                'success': True,
                'message': '调度算法执行成功',
                'data': result
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'调度算法执行失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        return Response({
            'success': False,
            'message': f'请求处理失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_algorithm_info(request):
    """
    获取可用算法信息
    """
    try:
        algorithm_info = get_algorithm_info()
        
        return Response({
            'success': True,
            'data': algorithm_info
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'获取算法信息失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def validate_input_data(request):
    """
    验证输入数据
    """
    try:
        # 获取分段和胎位数据
        segments_data = request.data.get('segments', [])
        mold_positions_data = request.data.get('mold_positions', [])
        
        # 创建算法服务实例
        algorithm_service = AlgorithmService()
        
        # 验证数据
        validation_result = algorithm_service.validate_input_data(segments_data, mold_positions_data)
        
        return Response({
            'success': True,
            'data': validation_result
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'数据验证失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_schedule_history(request):
    """
    查询所有调度记录
    """
    try:
        # 获取查询参数
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 20))
        status_filter = request.GET.get('status', '')
        algorithm_type = request.GET.get('algorithm_type', '')
        
        # 构建查询
        queryset = SchedulingResult.objects.all()
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if algorithm_type:
            queryset = queryset.filter(algorithm_type__icontains=algorithm_type)
        
        # 分页
        paginator = Paginator(queryset, page_size)
        scheduling_results = paginator.get_page(page)
        
        # 序列化
        serializer = SchedulingResultListSerializer(scheduling_results, many=True)
        
        return Response({
            'success': True,
            'data': {
                'results': serializer.data,
                'total': paginator.count,
                'page': page,
                'page_size': page_size,
                'total_pages': paginator.num_pages
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_schedule_detail(request, schedule_id):
    """
    获取调度结果详情
    """
    try:
        scheduling_result = SchedulingResult.objects.get(id=schedule_id)
        serializer = SchedulingResultSerializer(scheduling_result)
        
        return Response({
            'success': True,
            'data': serializer.data
        })
        
    except SchedulingResult.DoesNotExist:
        return Response({
            'success': False,
            'message': '调度结果不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def download_schedule_result(request, schedule_id):
    """
    下载调度结果文件
    """
    try:
        scheduling_result = SchedulingResult.objects.get(id=schedule_id)
        
        if not scheduling_result.result_file_path:
            return Response({
                'success': False,
                'message': '结果文件不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # 构建文件路径
        file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
                                'taiweifenduansuanfa', scheduling_result.result_file_path)
        
        if not os.path.exists(file_path):
            return Response({
                'success': False,
                'message': '文件不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # 返回文件
        response = FileResponse(open(file_path, 'rb'))
        response['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        response['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
        
        return response
        
    except SchedulingResult.DoesNotExist:
        return Response({
            'success': False,
            'message': '调度结果不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'message': f'下载失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def upload_files(request):
    """
    上传文件接口 - 保存到数据导入目录
    """
    try:
        file = request.FILES.get('file')
        file_type = request.data.get('file_type', 'other')
        
        if not file:
            return Response({
                'success': False,
                'message': '文件是必需的'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 验证文件类型（只允许Excel文件）
        allowed_extensions = ['.xlsx', '.xls']
        file_extension = os.path.splitext(file.name)[1].lower()
        
        if file_extension not in allowed_extensions:
            return Response({
                'success': False,
                'message': '只支持Excel文件格式(.xlsx, .xls)'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 构建目标路径 - 保存到数据导入目录
        target_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'taiweifenduansuanfa', '数据导入'
        )
        
        # 确保目录存在
        os.makedirs(target_dir, exist_ok=True)
        
        # 生成唯一文件名（避免重名）
        import time
        timestamp = int(time.time())
        filename = f"{timestamp}_{file.name}"
        file_path = os.path.join(target_dir, filename)
        
        # 保存文件到目标目录
        with open(file_path, 'wb+') as destination:
            for chunk in file.chunks():
                destination.write(chunk)
        
        # 创建上传文件记录（保存相对路径）
        relative_path = os.path.join('taiweifenduansuanfa', '数据导入', filename)
        uploaded_file = UploadedFile.objects.create(
            file=relative_path,  # 保存相对路径
            file_type=file_type,
            original_name=file.name,
            file_path=relative_path
        )
        
        # 处理文件（如果需要）
        try:
            # 直接调用Excel导入功能，避免路径解析问题
            from ..tasks.algorithm_service import algorithm_service
            result = algorithm_service.import_excel_to_database_direct(file_path, uploaded_file)
            
            serializer = UploadedFileSerializer(uploaded_file)
            
            return Response({
                'success': True,
                'message': '文件上传成功',
                'data': {
                    'file': serializer.data,
                    'process_result': result,
                    'file_path': relative_path
                }
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'文件处理失败: {str(e)}',
                'data': {
                    'file': UploadedFileSerializer(uploaded_file).data,
                    'file_path': relative_path
                }
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        return Response({
            'success': False,
            'message': f'上传失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_uploaded_files(request):
    """
    获取上传文件列表
    """
    try:
        # 获取查询参数
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 20))
        file_type = request.GET.get('file_type', '')
        
        # 构建查询
        queryset = UploadedFile.objects.all()
        if file_type:
            queryset = queryset.filter(file_type=file_type)
        
        # 分页
        paginator = Paginator(queryset, page_size)
        uploaded_files = paginator.get_page(page)
        
        # 序列化
        serializer = UploadedFileListSerializer(uploaded_files, many=True)
        
        return Response({
            'success': True,
            'data': {
                'files': serializer.data,
                'total': paginator.count,
                'page': page,
                'page_size': page_size,
                'total_pages': paginator.num_pages
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_segments(request):
    """
    获取分段信息列表
    """
    try:
        # 获取查询参数
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 20))
        ship_number = request.GET.get('ship_number', '')
        block_number = request.GET.get('block_number', '')
        
        # 构建查询
        queryset = Segment.objects.all()
        if ship_number:
            queryset = queryset.filter(ship_number__icontains=ship_number)
        if block_number:
            queryset = queryset.filter(block_number__icontains=block_number)
        
        # 分页
        paginator = Paginator(queryset, page_size)
        segments = paginator.get_page(page)
        
        # 序列化
        serializer = SegmentListSerializer(segments, many=True)
        
        return Response({
            'success': True,
            'data': {
                'segments': serializer.data,
                'total': paginator.count,
                'page': page,
                'page_size': page_size,
                'total_pages': paginator.num_pages
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def create_segment(request):
    """
    创建分段信息
    """
    try:
        serializer = SegmentSerializer(data=request.data)
        if serializer.is_valid():
            segment = serializer.save()
            return Response({
                'success': True,
                'message': '分段创建成功',
                'data': SegmentSerializer(segment).data
            }, status=status.HTTP_201_CREATED)
        else:
            return Response({
                'success': False,
                'message': '数据验证失败',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        return Response({
            'success': False,
            'message': f'创建分段失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['PUT'])
@permission_classes([AllowAny])
def update_segment(request, segment_id):
    """
    更新分段信息
    """
    try:
        segment = Segment.objects.get(id=segment_id)
        serializer = SegmentSerializer(segment, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'message': '分段更新成功',
                'data': serializer.data
            })
        else:
            return Response({
                'success': False,
                'message': '数据验证失败',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Segment.DoesNotExist:
        return Response({
            'success': False,
            'message': '分段不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'message': f'更新分段失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_segment(request, segment_id):
    """
    删除分段信息
    """
    try:
        segment = Segment.objects.get(id=segment_id)
        segment.delete()
        return Response({
            'success': True,
            'message': '分段删除成功'
        })
        
    except Segment.DoesNotExist:
        return Response({
            'success': False,
            'message': '分段不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'message': f'删除分段失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_segment_detail(request, segment_id):
    """
    获取分段详细信息
    """
    try:
        segment = Segment.objects.get(id=segment_id)
        serializer = SegmentSerializer(segment)
        return Response({
            'success': True,
            'data': serializer.data
        })
        
    except Segment.DoesNotExist:
        return Response({
            'success': False,
            'message': '分段不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_mold_positions(request):
    """
    获取胎位信息列表
    """
    try:
        # 获取查询参数
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 20))
        position_ID = request.GET.get('position_ID', '')
        labor_team = request.GET.get('labor_team', '')
        
        # 构建查询
        queryset = MoldPosition.objects.all()
        if position_ID:
            queryset = queryset.filter(position_ID__icontains=position_ID)
        if labor_team:
            queryset = queryset.filter(labor_team__icontains=labor_team)
        
        # 分页
        paginator = Paginator(queryset, page_size)
        mold_positions = paginator.get_page(page)
        
        # 序列化
        serializer = MoldPositionListSerializer(mold_positions, many=True)
        
        return Response({
            'success': True,
            'data': {
                'mold_positions': serializer.data,
                'total': paginator.count,
                'page': page,
                'page_size': page_size,
                'total_pages': paginator.num_pages
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def create_mold_position(request):
    """
    创建胎位信息
    """
    try:
        serializer = MoldPositionSerializer(data=request.data)
        if serializer.is_valid():
            mold_position = serializer.save()
            return Response({
                'success': True,
                'message': '胎位创建成功',
                'data': MoldPositionSerializer(mold_position).data
            }, status=status.HTTP_201_CREATED)
        else:
            return Response({
                'success': False,
                'message': '数据验证失败',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        return Response({
            'success': False,
            'message': f'创建胎位失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['PUT'])
@permission_classes([AllowAny])
def update_mold_position(request, position_id):
    """
    更新胎位信息
    """
    try:
        mold_position = MoldPosition.objects.get(id=position_id)
        serializer = MoldPositionSerializer(mold_position, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'message': '胎位更新成功',
                'data': serializer.data
            })
        else:
            return Response({
                'success': False,
                'message': '数据验证失败',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except MoldPosition.DoesNotExist:
        return Response({
            'success': False,
            'message': '胎位不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'message': f'更新胎位失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_mold_position(request, position_id):
    """
    删除胎位信息
    """
    try:
        mold_position = MoldPosition.objects.get(id=position_id)
        mold_position.delete()
        return Response({
            'success': True,
            'message': '胎位删除成功'
        })
        
    except MoldPosition.DoesNotExist:
        return Response({
            'success': False,
            'message': '胎位不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'message': f'删除胎位失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_mold_position_detail(request, position_id):
    """
    获取胎位详细信息
    """
    try:
        mold_position = MoldPosition.objects.get(id=position_id)
        serializer = MoldPositionSerializer(mold_position)
        return Response({
            'success': True,
            'data': serializer.data
        })
        
    except MoldPosition.DoesNotExist:
        return Response({
            'success': False,
            'message': '胎位不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_statistics(request):
    """
    获取统计信息
    """
    try:
        stats = get_scheduling_statistics()
        
        return Response({
            'success': True,
            'data': stats
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'获取统计信息失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def run_dqn_scheduling(request):
    """
    运行DQN调度算法
    """
    try:
        # 获取DQN参数
        episodes = request.data.get('episodes', 3)
        batch_size = request.data.get('batch_size', 128)
        seed = request.data.get('seed', 43)
        save_interval = request.data.get('save_interval', 5)
        
        # 验证参数
        if episodes < 1 or episodes > 1000:
            return Response({
                'success': False,
                'message': '训练轮次必须在1-1000之间'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if batch_size < 32 or batch_size > 512:
            return Response({
                'success': False,
                'message': '批次大小必须在32-512之间'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 运行DQN算法
        from django.core.management import call_command
        from io import StringIO
        from django.test.utils import override_settings
        
        # 捕获命令输出
        out = StringIO()
        
        try:
            call_command(
                'run_dqn_scheduling',
                episodes=episodes,
                batch_size=batch_size,
                seed=seed,
                save_interval=save_interval,
                stdout=out
            )
            
            output = out.getvalue()
            
            return Response({
                'success': True,
                'message': 'DQN调度算法执行成功',
                'data': {
                    'output': output,
                    'parameters': {
                        'episodes': episodes,
                        'batch_size': batch_size,
                        'seed': seed,
                        'save_interval': save_interval
                    }
                }
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'message': f'DQN算法执行失败: {str(e)}',
                'output': out.getvalue()
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        return Response({
            'success': False,
            'message': f'请求处理失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_dqn_training_progress(request):
    """
    获取DQN训练进度数据
    """
    try:
        import pymysql
        from config import get_database_config
        
        # 获取数据库配置
        config = get_database_config()
        
        # 连接数据库
        connection = pymysql.connect(**config)
        cursor = connection.cursor(pymysql.cursors.DictCursor)
        
        # 获取查询参数
        seed = request.GET.get('seed', None)
        limit = int(request.GET.get('limit', 100))
        
        # 构建查询
        query = """
        SELECT episode, total_episodes, seed, segments_count, makespan, reward, 
               epsilon, std_value, monthly_std_segments, created_at
        FROM dqn_training_progress
        """
        params = []
        
        if seed:
            query += " WHERE seed = %s"
            params.append(seed)
        
        query += " ORDER BY created_at DESC LIMIT %s"
        params.append(limit)
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return Response({
            'success': True,
            'data': {
                'training_progress': results,
                'total': len(results)
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询DQN训练进度失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_dqn_batch_results(request):
    """
    获取DQN批量训练结果
    """
    try:
        import pymysql
        import json
        from config import get_database_config
        
        # 获取数据库配置
        config = get_database_config()
        
        # 连接数据库
        connection = pymysql.connect(**config)
        cursor = connection.cursor(pymysql.cursors.DictCursor)
        
        # 获取查询参数
        seed = request.GET.get('seed', None)
        limit = int(request.GET.get('limit', 10))
        
        # 构建查询
        query = """
        SELECT batch_num, seed, segments_count, episodes_completed,
               makespan_history, reward_history, epsilon_history,
               std_value_history, std_segments_history,
               best_makespan_episode, best_std_dev_velue_episode,
               best_monthly_std_segments_episode, created_at
        FROM dqn_batch_results
        """
        params = []
        
        if seed:
            query += " WHERE seed = %s"
            params.append(seed)
        
        query += " ORDER BY created_at DESC LIMIT %s"
        params.append(limit)
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        
        # 解析JSON字段
        for result in results:
            if result['makespan_history']:
                result['makespan_history'] = json.loads(result['makespan_history'])
            if result['reward_history']:
                result['reward_history'] = json.loads(result['reward_history'])
            if result['epsilon_history']:
                result['epsilon_history'] = json.loads(result['epsilon_history'])
            if result['std_value_history']:
                result['std_value_history'] = json.loads(result['std_value_history'])
            if result['std_segments_history']:
                result['std_segments_history'] = json.loads(result['std_segments_history'])
            if result['best_makespan_episode']:
                result['best_makespan_episode'] = json.loads(result['best_makespan_episode'])
            if result['best_std_dev_velue_episode']:
                result['best_std_dev_velue_episode'] = json.loads(result['best_std_dev_velue_episode'])
            if result['best_monthly_std_segments_episode']:
                result['best_monthly_std_segments_episode'] = json.loads(result['best_monthly_std_segments_episode'])
        
        cursor.close()
        connection.close()
        
        return Response({
            'success': True,
            'data': {
                'batch_results': results,
                'total': len(results)
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询DQN批量结果失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_dqn_final_results(request):
    """
    获取DQN最终训练结果
    """
    try:
        import pymysql
        from config import get_database_config
        
        # 获取数据库配置
        config = get_database_config()
        
        # 连接数据库
        connection = pymysql.connect(**config)
        cursor = connection.cursor(pymysql.cursors.DictCursor)
        
        # 获取查询参数
        seed = request.GET.get('seed', None)
        limit = int(request.GET.get('limit', 10))
        
        # 构建查询
        query = """
        SELECT seed, segments_count, episodes, final_makespan, final_reward,
               final_epsilon, final_std_value, final_monthly_std_segments, created_at
        FROM dqn_final_results
        """
        params = []
        
        if seed:
            query += " WHERE seed = %s"
            params.append(seed)
        
        query += " ORDER BY created_at DESC LIMIT %s"
        params.append(limit)
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return Response({
            'success': True,
            'data': {
                'final_results': results,
                'total': len(results)
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询DQN最终结果失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_dqn_training_summary(request):
    """
    获取DQN训练摘要
    """
    try:
        import pymysql
        from config import get_database_config
        
        # 获取数据库配置
        config = get_database_config()
        
        # 连接数据库
        connection = pymysql.connect(**config)
        cursor = connection.cursor(pymysql.cursors.DictCursor)
        
        # 获取查询参数
        seed = request.GET.get('seed', None)
        limit = int(request.GET.get('limit', 10))
        
        # 构建查询
        query = """
        SELECT s.id, s.seed, s.segments_count, s.episodes, s.total_episodes, s.created_at,
               d.episode, d.makespan, d.reward, d.epsilon, d.load_balance, d.std_segments
        FROM dqn_training_summary s
        LEFT JOIN dqn_training_details d ON s.id = d.summary_id
        """
        params = []
        
        if seed:
            query += " WHERE s.seed = %s"
            params.append(seed)
        
        query += " ORDER BY s.created_at DESC, d.episode ASC LIMIT %s"
        params.append(limit)
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        
        # 组织数据结构
        summary_data = {}
        for result in results:
            summary_id = result['id']
            if summary_id not in summary_data:
                summary_data[summary_id] = {
                    'summary': {
                        'id': result['id'],
                        'seed': result['seed'],
                        'segments_count': result['segments_count'],
                        'episodes': result['episodes'],
                        'total_episodes': result['total_episodes'],
                        'created_at': result['created_at']
                    },
                    'details': []
                }
            
            if result['episode']:
                summary_data[summary_id]['details'].append({
                    'episode': result['episode'],
                    'makespan': result['makespan'],
                    'reward': result['reward'],
                    'epsilon': result['epsilon'],
                    'load_balance': result['load_balance'],
                    'std_segments': result['std_segments']
                })
        
        cursor.close()
        connection.close()
        
        return Response({
            'success': True,
            'data': {
                'training_summary': list(summary_data.values()),
                'total': len(summary_data)
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询DQN训练摘要失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR) 


@api_view(['POST'])
@permission_classes([AllowAny])
def import_excel_to_database(request):
    """
    专门用于将Excel文件导入数据库的接口
    """
    try:
        file = request.FILES.get('file')
        file_type = request.data.get('file_type', 'other')
        
        if not file:
            return Response({
                'success': False,
                'message': '文件是必需的'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 验证文件类型（只允许Excel文件）
        allowed_extensions = ['.xlsx', '.xls']
        file_extension = os.path.splitext(file.name)[1].lower()
        
        if file_extension not in allowed_extensions:
            return Response({
                'success': False,
                'message': '只支持Excel文件格式(.xlsx, .xls)'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 验证文件类型
        if file_type not in ['mold', 'segment', 'init_position']:
            return Response({
                'success': False,
                'message': '文件类型必须是: mold(胎位信息), segment(分段信息), init_position(初始胎位信息)'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 构建目标路径 - 保存到数据导入目录
        target_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'taiweifenduansuanfa', '数据导入'
        )
        
        # 确保目录存在
        os.makedirs(target_dir, exist_ok=True)
        
        # 生成唯一文件名（避免重名）
        import time
        timestamp = int(time.time())
        filename = f"{timestamp}_{file.name}"
        file_path = os.path.join(target_dir, filename)
        
        # 保存文件到目标目录
        with open(file_path, 'wb+') as destination:
            for chunk in file.chunks():
                destination.write(chunk)
        
        # 创建上传文件记录（保存相对路径和绝对路径）
        relative_path = os.path.join('taiweifenduansuanfa', '数据导入', filename)
        uploaded_file = UploadedFile.objects.create(
            file=None,  # 不设置file字段，避免Django自动路径解析
            file_type=file_type,
            original_name=file.name,
            file_path=file_path  # 保存绝对路径
        )
        
        # 使用import_excel_to_mysql.py导入数据库
        try:
            from ..tasks.algorithm_service import algorithm_service
            
            # 直接传递文件的绝对路径，避免路径解析问题
            result = algorithm_service.import_excel_to_database_direct(file_path, uploaded_file)
            
            serializer = UploadedFileSerializer(uploaded_file)
            
            return Response({
                'success': True,
                'message': 'Excel文件导入数据库成功',
                'data': {
                    'file': serializer.data,
                    'import_result': result,
                    'file_path': relative_path
                }
            })
            
        except Exception as e:
            # 如果导入失败，标记文件状态
            uploaded_file.mark_as_failed(str(e))
            
            return Response({
                'success': False,
                'message': f'Excel文件导入数据库失败: {str(e)}',
                'data': {
                    'file': UploadedFileSerializer(uploaded_file).data,
                    'file_path': relative_path
                }
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        return Response({
            'success': False,
            'message': f'处理失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_database_import_status(request):
    """
    获取数据库导入状态
    """
    try:
        from ..models import UploadedFile
        
        # 获取查询参数
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 20))
        file_type = request.GET.get('file_type', '')
        status_filter = request.GET.get('status', '')
        
        # 构建查询
        queryset = UploadedFile.objects.all()
        if file_type:
            queryset = queryset.filter(file_type=file_type)
        if status_filter:
            queryset = queryset.filter(processing_status=status_filter)
        
        # 分页
        paginator = Paginator(queryset, page_size)
        uploaded_files = paginator.get_page(page)
        
        # 序列化
        serializer = UploadedFileListSerializer(uploaded_files, many=True)
        
        # 统计信息
        total_files = UploadedFile.objects.count()
        processed_files = UploadedFile.objects.filter(is_processed=True).count()
        failed_files = UploadedFile.objects.filter(processing_status='failed').count()
        pending_files = UploadedFile.objects.filter(processing_status='pending').count()
        
        return Response({
            'success': True,
            'data': {
                'files': serializer.data,
                'total': paginator.count,
                'page': page,
                'page_size': page_size,
                'total_pages': paginator.num_pages,
                'statistics': {
                    'total_files': total_files,
                    'processed_files': processed_files,
                    'failed_files': failed_files,
                    'pending_files': pending_files
                }
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR) 


@api_view(['GET'])
@permission_classes([AllowAny])
def get_segment_scheduling_details(request):
    """
    获取分段调度详情列表
    """
    try:
        from ..models import SegmentSchedulingDetail
        
        # 获取查询参数
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 20))
        scheduling_result_id = request.GET.get('scheduling_result_id', '')
        
        # 构建查询
        queryset = SegmentSchedulingDetail.objects.all()
        if scheduling_result_id:
            queryset = queryset.filter(scheduling_result_id=scheduling_result_id)
        
        # 分页
        paginator = Paginator(queryset, page_size)
        details = paginator.get_page(page)
        
        # 序列化
        from ..serializers import SegmentSchedulingDetailSerializer
        serializer = SegmentSchedulingDetailSerializer(details, many=True)
        
        return Response({
            'success': True,
            'data': {
                'details': serializer.data,
                'total': paginator.count,
                'page': page,
                'page_size': page_size,
                'total_pages': paginator.num_pages
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_segment_scheduling_detail(request, detail_id):
    """
    获取分段调度详情
    """
    try:
        from ..models import SegmentSchedulingDetail
        
        detail = SegmentSchedulingDetail.objects.get(id=detail_id)
        from ..serializers import SegmentSchedulingDetailSerializer
        serializer = SegmentSchedulingDetailSerializer(detail)
        
        return Response({
            'success': True,
            'data': serializer.data
        })
        
    except SegmentSchedulingDetail.DoesNotExist:
        return Response({
            'success': False,
            'message': '分段调度详情不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_mold_position_utilizations(request):
    """
    获取胎位利用率列表
    """
    try:
        from ..models import MoldPositionUtilization
        
        # 获取查询参数
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 20))
        scheduling_result_id = request.GET.get('scheduling_result_id', '')
        
        # 构建查询
        queryset = MoldPositionUtilization.objects.all()
        if scheduling_result_id:
            queryset = queryset.filter(scheduling_result_id=scheduling_result_id)
        
        # 分页
        paginator = Paginator(queryset, page_size)
        utilizations = paginator.get_page(page)
        
        # 序列化
        from ..serializers import MoldPositionUtilizationSerializer
        serializer = MoldPositionUtilizationSerializer(utilizations, many=True)
        
        return Response({
            'success': True,
            'data': {
                'utilizations': serializer.data,
                'total': paginator.count,
                'page': page,
                'page_size': page_size,
                'total_pages': paginator.num_pages
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_mold_position_utilization(request, utilization_id):
    """
    获取胎位利用率详情
    """
    try:
        from ..models import MoldPositionUtilization
        
        utilization = MoldPositionUtilization.objects.get(id=utilization_id)
        from ..serializers import MoldPositionUtilizationSerializer
        serializer = MoldPositionUtilizationSerializer(utilization)
        
        return Response({
            'success': True,
            'data': serializer.data
        })
        
    except MoldPositionUtilization.DoesNotExist:
        return Response({
            'success': False,
            'message': '胎位利用率记录不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_abnormal_segments(request):
    """
    获取异常分段列表
    """
    try:
        from ..models import AbnormalSegment
        
        # 获取查询参数
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 20))
        scheduling_result_id = request.GET.get('scheduling_result_id', '')
        
        # 构建查询
        queryset = AbnormalSegment.objects.all()
        if scheduling_result_id:
            queryset = queryset.filter(scheduling_result_id=scheduling_result_id)
        
        # 分页
        paginator = Paginator(queryset, page_size)
        abnormal_segments = paginator.get_page(page)
        
        # 序列化
        from ..serializers import AbnormalSegmentSerializer
        serializer = AbnormalSegmentSerializer(abnormal_segments, many=True)
        
        return Response({
            'success': True,
            'data': {
                'abnormal_segments': serializer.data,
                'total': paginator.count,
                'page': page,
                'page_size': page_size,
                'total_pages': paginator.num_pages
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_scheduling_summaries(request):
    """
    获取调度汇总列表
    """
    try:
        from ..models import SchedulingSummary
        
        # 获取查询参数
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 20))
        scheduling_result_id = request.GET.get('scheduling_result_id', '')
        
        # 构建查询
        queryset = SchedulingSummary.objects.all()
        if scheduling_result_id:
            queryset = queryset.filter(scheduling_result_id=scheduling_result_id)
        
        # 分页
        paginator = Paginator(queryset, page_size)
        summaries = paginator.get_page(page)
        
        # 序列化
        from ..serializers import SchedulingSummarySerializer
        serializer = SchedulingSummarySerializer(summaries, many=True)
        
        return Response({
            'success': True,
            'data': {
                'summaries': serializer.data,
                'total': paginator.count,
                'page': page,
                'page_size': page_size,
                'total_pages': paginator.num_pages
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_scheduling_summary(request, summary_id):
    """
    获取调度汇总详情
    """
    try:
        from ..models import SchedulingSummary
        
        summary = SchedulingSummary.objects.get(id=summary_id)
        from ..serializers import SchedulingSummarySerializer
        serializer = SchedulingSummarySerializer(summary)
        
        return Response({
            'success': True,
            'data': serializer.data
        })
        
    except SchedulingSummary.DoesNotExist:
        return Response({
            'success': False,
            'message': '调度汇总记录不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_scheduling_details_by_result(request, scheduling_result_id):
    """
    根据调度结果ID获取完整调度详情
    """
    try:
        from ..models import (
            SchedulingResult, SegmentSchedulingDetail, 
            AbnormalSegment, MoldPositionUtilization, SchedulingSummary
        )
        
        # 获取调度结果
        scheduling_result = SchedulingResult.objects.get(id=scheduling_result_id)
        
        # 获取相关详情数据
        segment_details = SegmentSchedulingDetail.objects.filter(
            scheduling_result_id=scheduling_result_id
        )
        abnormal_segments = AbnormalSegment.objects.filter(
            scheduling_result_id=scheduling_result_id
        )
        position_utilizations = MoldPositionUtilization.objects.filter(
            scheduling_result_id=scheduling_result_id
        )
        summary = SchedulingSummary.objects.filter(
            scheduling_result_id=scheduling_result_id
        ).first()
        
        # 序列化
        from ..serializers import (
            SchedulingResultSerializer, SegmentSchedulingDetailSerializer,
            AbnormalSegmentSerializer, MoldPositionUtilizationSerializer,
            SchedulingSummarySerializer
        )
        
        return Response({
            'success': True,
            'data': {
                'scheduling_result': SchedulingResultSerializer(scheduling_result).data,
                'segment_scheduling_details': SegmentSchedulingDetailSerializer(segment_details, many=True).data,
                'abnormal_segments': AbnormalSegmentSerializer(abnormal_segments, many=True).data,
                'mold_position_utilizations': MoldPositionUtilizationSerializer(position_utilizations, many=True).data,
                'scheduling_summary': SchedulingSummarySerializer(summary).data if summary else None
            }
        })
        
    except SchedulingResult.DoesNotExist:
        return Response({
            'success': False,
            'message': '调度结果不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'message': f'查询失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR) 