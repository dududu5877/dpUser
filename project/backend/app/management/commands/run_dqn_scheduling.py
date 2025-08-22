import os
import sys
import django
import pandas as pd
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import datetime, timedelta

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
sys.path.append(project_root)

# 导入DQN算法相关模块
from taiweifenduansuanfa.main_CGDQN_pytorch_balance import (
    SchedulingEnvironment, DQNAgent, get_sample_data
)
from taiweifenduansuanfa.mysql_input import input_info_from_mysql, MySQLInput

# 在handle方法中导入Django模型，避免导入错误


class Command(BaseCommand):
    help = '运行DQN调度算法并保存结果到数据库'

    def add_arguments(self, parser):
        parser.add_argument(
            '--episodes',
            type=int,
            default=3,
            help='训练轮次数量 (默认: 3)'
        )
        parser.add_argument(
            '--batch-size',
            type=int,
            default=128,
            help='批次大小 (默认: 128)'
        )
        parser.add_argument(
            '--seed',
            type=int,
            default=43,
            help='随机种子 (默认: 43)'
        )
        parser.add_argument(
            '--save-interval',
            type=int,
            default=5,
            help='模型保存间隔 (默认: 5)'
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('开始运行DQN调度算法...')
        )

        # 设置随机种子
        import random
        import numpy as np
        import torch
        seed = options['seed']
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)

        # 导入Django模型
        try:
            from app.models import SchedulingResult, UploadedFile
        except ImportError:
            self.stdout.write(
                self.style.ERROR('无法导入Django模型，跳过Django数据库保存')
            )
            SchedulingResult = None
            UploadedFile = None

        try:
            # 读取分段和胎位信息
            full_segments, full_positions, earliest_start_time = input_info_from_mysql()
            self.stdout.write(
                f"分段数量: {len(full_segments)}, 胎位数量: {len(full_positions)}"
            )

            # 创建MySQL连接
            mysql_input = MySQLInput()
            mysql_input.connect()
            
            # 重置数据库中的调度数据
            mysql_input.reset_scheduling_data()
            
            # 创建环境
            env = SchedulingEnvironment(full_segments, full_positions, mysql_input)
            env.reset()
            
            # 创建DQN代理
            state_size = env.state_size
            action_size = env.action_size
            agent = DQNAgent(state_size, action_size)

            # 训练参数
            episodes = options['episodes']
            batch_size = options['batch_size']
            save_interval = options['save_interval']

            # 记录历史数据
            makespan_history = []
            std_value_history = []
            reward_history = []
            epsilon_history = []
            std_segments_history = []
            best_makespan_episode = []
            best_std_dev_velue_episode = []
            best_monthly_std_segments_episode = []

            # 最佳结果记录
            best_makespan = datetime(2030, 4, 20)
            best_makespan_episode_one = None
            best_std_dev_value = float('inf')
            best_std_dev_value_episode_one = None
            best_monthly_std_segments = float('inf')
            best_monthly_std_segments_episode_one = None

            num = 0  # 训练数据保存次数

            # 训练过程
            for e in range(episodes):
                self.stdout.write(f"开始训练 Episode {e + 1}/{episodes}")
                
                # 保存模型
                if (e + 1) % save_interval == 0:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    model_dir = 'taiweifenduansuanfa/EnhanceDQN_data_export/models'
                    if not os.path.exists(model_dir):
                        os.makedirs(model_dir)
                    model_path = f'{model_dir}/{timestamp}_{len(full_segments)}model_epoch_{e + 1}.pth'
                    torch.save(agent.model.state_dict(), model_path)
                    self.stdout.write(f"模型已保存到: {model_path}")

                # 重置环境
                state = env.reset()
                state = np.reshape(state, [1, env.state_size])
                total_reward = 0
                done = False

                # 按照胎位的空闲时间排序
                unavailable_position = set()
                while not done:
                    # 按照胎位的空闲时间排序，并过滤掉不可用的胎位
                    sorted_positions = sorted(range(len(env.mold_positions)),
                                              key=lambda x: (env.mold_positions[x].current_value, env.mold_positions[x].last_finish_time, env.mold_positions[x].area))
                    available_positions = [pos for pos in sorted_positions if pos not in unavailable_position]

                    if not available_positions:
                        done = True
                        self.stdout.write("没有可用的胎位，结束当前episode")
                        break

                    # 从可用的胎位中选择第一个胎位
                    position_idx = available_positions[0]
                    position = env.mold_positions[position_idx]

                    # 获取当前胎位适合的分段索引
                    suitable_segments = env.get_suitable_segments(position, env.segments)
                    
                    # 代理选择分段
                    action = agent.act(state, suitable_segments)
                    if action is None:
                        unavailable_position.add(position_idx)
                        continue
                        
                    # 执行动作
                    next_state, reward, done = env.step(env.mold_positions[position_idx], action)
                    next_state = np.reshape(next_state, [1, env.state_size])

                    # 将经验存储到记忆回放缓冲区
                    agent.remember(state, action, reward, next_state, done)
                    
                    # 如果调度成功，更新数据库
                    if action is not None and env.mold_positions[position_idx] is not None:
                        segment = env.segments[action]
                        position = env.mold_positions[position_idx]
                        if env.mysql_input:
                            env.mysql_input.update_segment_scheduling(
                                segment, position, 
                                segment.scheduled_start, 
                                segment.scheduled_finish
                            )

                    # 更新状态和总奖励
                    state = next_state
                    total_reward += reward

                    if done:
                        break

                # 记录相关指标
                scheduled_segments = [seg for seg in env.segments if seg.scheduled_start is not None]
                if scheduled_segments:
                    makespan_min = min([seg.scheduled_start for seg in scheduled_segments])
                    makespan = max([seg.scheduled_finish for seg in scheduled_segments])
                    makespan_time = (makespan - earliest_start_time).days
                    makespan_history.append(makespan)
                else:
                    makespan_min = earliest_start_time
                    makespan = earliest_start_time
                    makespan_time = 0
                    makespan_history.append(earliest_start_time)

                reward_history.append(total_reward / (env.current_time + 1))
                epsilon_history.append(agent.epsilon)
                
                # 计算产值均衡性
                if makespan_time > 0:
                    daily_values = [sum(seg.length * seg.width * seg.building_period/(position.area * makespan_time) 
                                      for seg in env.segments if seg.mold_position == position) 
                                  for position in env.mold_positions]
                    std_value = np.std(daily_values)
                else:
                    std_value = 0
                std_value_history.append(std_value)
                
                # 更新月度标准差
                env.update_monthly_std_segments()
                std_segments_history.append(env.monthly_std_segments)

                # 保存训练进度到MySQL数据库
                if mysql_input and hasattr(mysql_input, 'save_training_progress'):
                    mysql_input.save_training_progress(
                        episode=e + 1,
                        total_episodes=episodes,
                        seed=seed,
                        segments_count=len(full_segments),
                        makespan=makespan,
                        reward=total_reward / (env.current_time + 1) if env.current_time > 0 else 0,
                        epsilon=agent.epsilon,
                        std_value=std_value,
                        monthly_std_segments=env.monthly_std_segments if hasattr(env, 'monthly_std_segments') else 0
                    )

                # 更新最佳结果
                if makespan < best_makespan:
                    best_makespan = makespan
                    best_makespan_episode_one = e
                best_makespan_episode.append(best_makespan_episode_one)

                if std_value < best_std_dev_value:
                    best_std_dev_value = std_value
                    best_std_dev_value_episode_one = e
                best_std_dev_velue_episode.append(best_std_dev_value_episode_one)

                if env.monthly_std_segments < best_monthly_std_segments:
                    best_monthly_std_segments = env.monthly_std_segments
                    best_monthly_std_segments_episode_one = e
                best_monthly_std_segments_episode.append(best_monthly_std_segments_episode_one)

                # 训练模型
                if len(agent.memory) > batch_size:
                    agent.replay(batch_size)

                # 更新目标网络
                if (e + 1) % 10 == 0:
                    agent.update_target_model()

                # 批量保存训练结果
                if (e + 1) % 100 == 0:  # 每100轮保存一次
                    if mysql_input and hasattr(mysql_input, 'save_batch_training_results'):
                        mysql_input.save_batch_training_results(
                            batch_num=num + 1,
                            seed=seed,
                            segments_count=len(full_segments),
                            episodes_completed=e + 1,
                            makespan_history=makespan_history,
                            reward_history=reward_history,
                            epsilon_history=epsilon_history,
                            std_value_history=std_value_history,
                            std_segments_history=std_segments_history,
                            best_makespan_episode=best_makespan_episode,
                            best_std_dev_velue_episode=best_std_dev_velue_episode,
                            best_monthly_std_segments_episode=best_monthly_std_segments_episode
                        )
                        num += 1
                        self.stdout.write(f"✅ 第 {e + 1} 轮训练结果已保存到MySQL")

                self.stdout.write(
                    f"Episode {e + 1} 完成 - Makespan: {makespan}, Epsilon: {agent.epsilon:.2f}"
                )

            # 保存最终模型
            timestamp = datetime.now().strftime("%Y%m%d_%H%M")
            model_dir = 'taiweifenduansuanfa/EnhanceDQN_data_export/models'
            if not os.path.exists(model_dir):
                os.makedirs(model_dir)
            final_model_path = f'{model_dir}/{len(full_segments)}_seed{seed}_segment_final_model_{timestamp}.pth'
            torch.save(agent.model.state_dict(), final_model_path)
            self.stdout.write(f"最终模型已保存到: {final_model_path}")

            # 保存训练结果到MySQL数据库
            if mysql_input and hasattr(mysql_input, 'save_training_results'):
                training_data = []
                for i in range(len(makespan_history)):
                    training_data.append({
                        'episode': i + 1,
                        'makespan': makespan_history[i],
                        'reward': reward_history[i],
                        'epsilon': epsilon_history[i],
                        'load_balance': std_value_history[i],
                        'std_segments': std_segments_history[i] if i < len(std_segments_history) else 0
                    })
                
                mysql_input.save_training_results(
                    seed=seed,
                    segments_count=len(full_segments),
                    episodes=episodes,
                    training_data=training_data
                )
                self.stdout.write("✅ 训练结果已保存到MySQL数据库")
            
            # 获取最终结果
            final_reward = reward_history[-1] if reward_history else 0
            final_epsilon = agent.epsilon
            final_std_value = std_value_history[-1] if std_value_history else 0
            final_monthly_std_segments = std_segments_history[-1] if std_segments_history else 0
            
            # 保存最终调度结果到MySQL
            if mysql_input and hasattr(mysql_input, 'save_final_scheduling_result'):
                mysql_input.save_final_scheduling_result(
                    seed=seed,
                    segments_count=len(full_segments),
                    episodes=episodes,
                    final_makespan=makespan,
                    final_reward=final_reward,
                    final_epsilon=final_epsilon,
                    final_std_value=final_std_value,
                    final_monthly_std_segments=final_monthly_std_segments
                )
                self.stdout.write("✅ 最终调度结果已保存到MySQL数据库")

            # 保存调度结果到数据库
            scheduled_segments = sum(1 for seg in env.segments if seg.scheduled_start is not None)
            abnormal_segments = len(env.segments) - scheduled_segments
            max_finish_time = max([seg.scheduled_finish for seg in env.segments if seg.scheduled_finish is not None], default=earliest_start_time)
            
            # 保存到MySQL数据库
            mysql_input.save_scheduling_result(
                task_name=f"DQN调度任务_{len(full_segments)}分段",
                description=f"使用DQN算法对{len(full_segments)}个分段进行调度",
                algorithm_type="DQN",
                rule="DQN强化学习",
                total_segments=len(env.segments),
                scheduled_segments=scheduled_segments,
                abnormal_segments=abnormal_segments,
                max_makespan=(max_finish_time - earliest_start_time).days,
                max_finish_time=max_finish_time,
                result_file_path=f"taiweifenduansuanfa/EnhanceDQN_data_export/data/{len(full_segments)}_segments_episode_{episodes}_{timestamp}.xlsx"
            )
            
            # 保存到Django数据库
            result_id = None
            try:
                result_id = env.save_scheduling_result_to_django(
                    task_name=f"DQN调度任务_{len(full_segments)}分段",
                    description=f"使用DQN算法对{len(full_segments)}个分段进行调度，训练轮次：{episodes}，种子：{seed}",
                    algorithm_type="DQN",
                    rule="DQN强化学习",
                    total_segments=len(env.segments),
                    scheduled_segments=scheduled_segments,
                    abnormal_segments=abnormal_segments,
                    max_makespan=(max_finish_time - earliest_start_time).days,
                    max_finish_time=max_finish_time,
                    result_file_path=f"taiweifenduansuanfa/EnhanceDQN_data_export/data/{len(full_segments)}_segments_episode_{episodes}_{timestamp}.xlsx"
                )
                if result_id:
                    self.stdout.write(f"✅ Django数据库保存成功，结果ID: {result_id}")
                else:
                    self.stdout.write("⚠️ Django数据库保存失败")
            except Exception as e:
                self.stdout.write(f"⚠️ Django数据库保存出错: {e}")
                result_id = None

            # 显示结果
            try:
                env.display_results()
            except Exception as e:
                self.stdout.write(f"⚠️ 显示结果时出错: {e}")
            
            # 关闭数据库连接
            if mysql_input:
                mysql_input.disconnect()

            self.stdout.write(
                self.style.SUCCESS(
                    f'DQN调度算法运行完成！\n'
                    f'调度结果已保存到数据库，ID: {result_id}\n'
                    f'总分段数: {len(env.segments)}\n'
                    f'已调度分段数: {scheduled_segments}\n'
                    f'异常分段数: {abnormal_segments}\n'
                    f'最大完工时间: {(max_finish_time - earliest_start_time).days} 天'
                )
            )

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'运行DQN调度算法时出错: {e}')
            )
            import traceback
            traceback.print_exc() 