from django.urls import path
from .views import api

urlpatterns = [
    # 调度算法相关接口
    path('schedule/', api.schedule_segments, name='schedule_segments'),
    path('schedule/history/', api.get_schedule_history, name='schedule_history'),
    path('schedule/<int:schedule_id>/', api.get_schedule_detail, name='schedule_detail'),
    path('schedule/<int:schedule_id>/download/', api.download_schedule_result, name='download_schedule_result'),
    
    # 算法信息接口
    path('algorithms/', api.get_algorithm_info, name='get_algorithm_info'),
    path('validate-data/', api.validate_input_data, name='validate_input_data'),
    
    # 文件上传接口
    path('upload/', api.upload_files, name='upload_files'),
    path('files/', api.get_uploaded_files, name='get_uploaded_files'),
    
    # Excel导入数据库接口
    path('import-excel/', api.import_excel_to_database, name='import_excel_to_database'),
    path('import-status/', api.get_database_import_status, name='get_database_import_status'),
    
    # 数据管理接口
    path('segments/', api.get_segments, name='get_segments'),
    path('segments/create/', api.create_segment, name='create_segment'),
    path('segments/<int:segment_id>/', api.get_segment_detail, name='get_segment_detail'),
    path('segments/<int:segment_id>/update/', api.update_segment, name='update_segment'),
    path('segments/<int:segment_id>/delete/', api.delete_segment, name='delete_segment'),
    
    path('mold-positions/', api.get_mold_positions, name='get_mold_positions'),
    path('mold-positions/create/', api.create_mold_position, name='create_mold_position'),
    path('mold-positions/<int:position_id>/', api.get_mold_position_detail, name='get_mold_position_detail'),
    path('mold-positions/<int:position_id>/update/', api.update_mold_position, name='update_mold_position'),
    path('mold-positions/<int:position_id>/delete/', api.delete_mold_position, name='delete_mold_position'),
    
    # 统计信息接口
    path('statistics/', api.get_statistics, name='get_statistics'),
    
    # DQN算法接口
    path('dqn/', api.run_dqn_scheduling, name='run_dqn_scheduling'),
    path('dqn/progress/', api.get_dqn_training_progress, name='get_dqn_training_progress'),
    path('dqn/batch-results/', api.get_dqn_batch_results, name='get_dqn_batch_results'),
    path('dqn/final-results/', api.get_dqn_final_results, name='get_dqn_final_results'),
    path('dqn/training-summary/', api.get_dqn_training_summary, name='get_dqn_training_summary'),
    
    # 调度详情管理接口
    path('segment-scheduling-details/', api.get_segment_scheduling_details, name='get_segment_scheduling_details'),
    path('segment-scheduling-details/<int:detail_id>/', api.get_segment_scheduling_detail, name='get_segment_scheduling_detail'),
    
    path('mold-position-utilizations/', api.get_mold_position_utilizations, name='get_mold_position_utilizations'),
    path('mold-position-utilizations/<int:utilization_id>/', api.get_mold_position_utilization, name='get_mold_position_utilization'),
    
    path('abnormal-segments/', api.get_abnormal_segments, name='get_abnormal_segments'),
    
    path('scheduling-summaries/', api.get_scheduling_summaries, name='get_scheduling_summaries'),
    path('scheduling-summaries/<int:summary_id>/', api.get_scheduling_summary, name='get_scheduling_summary'),
    
    path('scheduling-details/<int:scheduling_result_id>/', api.get_scheduling_details_by_result, name='get_scheduling_details_by_result'),
] 