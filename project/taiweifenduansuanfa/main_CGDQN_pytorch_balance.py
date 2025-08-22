import numpy as np
import pandas as pd
import random
from collections import deque
# from keras.models import Sequential
# from keras.layers import Dense
# from keras.optimizers import Adam
import matplotlib.pyplot as plt
import os
from datetime import datetime, timedelta

import os
import sys
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)
from mysql_input import input_info_from_mysql, MySQLInput
from rules_schedule import Segment, MoldPosition, SchedulingSystem

import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
# from torch.utils.tensorboard import SummaryWriter

# 添加Django环境设置
import django
import os
import sys

# 添加项目根目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.append(project_root)

# 设置Django设置模块 - 根据运行环境动态设置
if 'DJANGO_SETTINGS_MODULE' not in os.environ:
    # 如果在Django环境中运行，使用相对路径
    if os.path.exists(os.path.join(project_root, 'backend', 'backend', 'settings.py')):
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.backend.settings')
    else:
        # 如果在其他环境中运行，尝试使用绝对路径
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.backend.settings')

# 全局变量，用于存储Django模型
SchedulingResult = None
UploadedFile = None

def setup_django():
    """设置Django环境"""
    global SchedulingResult, UploadedFile
    try:
        # 获取当前目录和项目根目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        
        print(f"🔍 当前目录: {current_dir}")
        print(f"🔍 项目根目录: {project_root}")
        
        # 添加项目根目录到Python路径
        if project_root not in sys.path:
            sys.path.insert(0, project_root)
            print(f"✅ 添加项目根目录到Python路径: {project_root}")
        
        # 添加backend目录到Python路径
        backend_path = os.path.join(project_root, 'backend')
        if backend_path not in sys.path:
            sys.path.insert(0, backend_path)
            print(f"✅ 添加backend目录到Python路径: {backend_path}")
        
        # 强制使用backend.settings
        os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'
        print("✅ 强制设置 backend.settings")
        
        print(f"🔍 Django设置模块: {os.environ.get('DJANGO_SETTINGS_MODULE')}")
        django.setup()
        
        # 尝试不同的导入路径
        try:
            from backend.app.models import SchedulingResult as SR, UploadedFile as UF
            print("✅ 从 backend.app.models 导入成功")
        except ImportError:
            try:
                from app.models import SchedulingResult as SR, UploadedFile as UF
                print("✅ 从 app.models 导入成功")
            except ImportError:
                print("❌ 无法导入Django模型")
                return False
        
        SchedulingResult = SR
        UploadedFile = UF
        print("✅ Django环境设置成功")
        return True
    except Exception as e:
        print(f"❌ Django设置失败: {e}")
        import traceback
        traceback.print_exc()
        print("继续运行，但不保存到Django数据库")
        return False

# 尝试设置Django环境
django_available = setup_django()

"""
2025年4月2日
用于修改规则，且导入正常数据
"""


# import ray
# from ray import tune


# # 分段类
# class Segment:
#     def __init__(self, segment_id, length, width, weight, segment_type, building_period, output_value):
#         self.segment_id = segment_id  # 分段ID
#         self.length = length  # 长度
#         self.width = width  # 宽度
#         self.weight = weight  # 重量
#         self.segment_type = segment_type  # 分段类型（平直/曲面）
#         self.building_period = building_period  # 建造周期
#         self.output_value = output_value  # 产值
#         self.scheduled_start = None  # 计划开始时间
#         self.scheduled_finish = None  # 计划完成时间
#         self.mold_position = None  # 分配的胎位

# # 胎位类
# class MoldPosition:
#     def __init__(self, position_id, length, width, load_capacity, placement_type ):
#         self.position_id = position_id  # 胎位ID
#         self.length = length  # 长度
#         self.width = width  # 宽度
#         self.load_capacity = load_capacity  # 承载能力
#         self.placement_type  = placement_type   # 胎位类型（平直/曲面）
#         self.occupied = False  # 是否被占用
#         self.last_finish_time = 0  # 上次完成时间
class SchedulingDataset(Dataset):
    def __init__(self, segments, mold_positions, standard_time):
        self.segments = segments
        self.mold_positions = mold_positions
        self.standard_time = standard_time
        self.memory = deque(maxlen=2000)

        # 假设我们有一些方法来生成经验数据
        # 这里我们只是简单地生成一些随机数据作为示例
        # 注释掉这些示例代码，因为它们使用了未定义的变量
        # for _ in range(2000):  # 生成2000条经验数据
        #     state = env._get_state()
        #     suitable_segments = env.get_suitable_segments(random.choice(mold_positions), segments)
        #     action = agent.act(state, suitable_segments) if suitable_segments else None
        #     next_state, reward, done = env.step(random.choice(mold_positions) if action is not None else None, action)
        #     next_state = np.reshape(next_state, [1, env.state_size])
        #     agent.remember(state, action, reward, next_state, done)
        #     self.memory.append((state, action, reward, next_state, done))

    def __len__(self):
        return len(self.memory)

    def __getitem__(self, idx):
        state, action, reward, next_state, done = self.memory[idx]
        return torch.tensor(state, dtype=torch.float32).squeeze(), action, reward, torch.tensor(next_state, dtype=torch.float32).squeeze(), done

# DQN 代理类
class DQNAgent():
    def __init__(self, state_size, action_size):
        # super().__init__() # 调用父类的构造函数
        self.state_size = state_size  # 状态空间的维度
        self.action_size = action_size  # 动作空间的维度
        self.memory = deque(maxlen=2000)  # 记忆回放缓冲区
        self.gamma = 0.99  # 折扣因子
        self.epsilon = 1.0  # 探索率
        self.epsilon_min = 0.0005  # 最小探索率 # 0.01
        self.epsilon_decay = 0.9995  # 探索率衰减  # 0.999
        self.learning_rate = 0.0005  # 学习率
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = self._build_model().to(self.device)  # 构建神经网络模型
        self.target_model = self._build_model().to(self.device)
        self.update_target_model()
        self.optimizer = optim.Adam(self.model.parameters(), lr=self.learning_rate)

    def update_target_model(self):
        """将当前网络的权重复制到目标网络"""
        # self.target_model.set_weights(self.model.get_weights())
        self.target_model.load_state_dict(self.model.state_dict())

    def _build_model(self):
        """构建神经网络模型"""
        # #2 定义模型架构
        model = nn.Sequential(
            nn.Linear(self.state_size, 512),
            nn.ReLU(),
            # nn.BatchNorm1d(512),
            nn.Dropout(0.2),
            nn.Linear(512, 256),
            nn.ReLU(),
            # nn.BatchNorm1d(256),
            nn.Dropout(0.2),
            nn.Linear(256, 128),
            nn.ReLU(),
            # nn.BatchNorm1d(128),
            nn.Dropout(0.2),
            nn.Linear(128, self.action_size)
        )
        return model



    def remember(self, state, action, reward, next_state, done):
        """将经验存储到记忆回放缓冲区"""
        self.memory.append((state, action, reward, next_state, done))

    # def act(self, state):
    #     """根据当前状态选择动作"""
    #     if np.random.rand() <= self.epsilon:  # 探索：随机选择动作
    #         return random.randrange(self.action_size)
    #     act_values = self.model.predict(state)  # 利用模型预测动作值
    #     return np.argmax(act_values[0])  # 选择值最大的动作

    # def act(self, state):
    #     """根据当前状态选择动作"""
    #     valid_actions = self.get_valid_actions(state)  # 获取当前状态下合适的胎位动作
    #     if not valid_actions:
    #         return None  # 如果没有合适的动作，返回 None 或其他默认值
    #     if np.random.rand() <= self.epsilon:  # 探索：随机选择动作
    #         return random.choice(valid_actions)
    #     act_values = self.model.predict(state)  # 利用模型预测动作值
    #     # 从合适的动作中选择值最大的动作
    #     return valid_actions[np.argmax([act_values[0][a] for a in valid_actions])]

    # def act(self, state,  valid_actions):
    #     """Choose an action from valid actions only."""
    #     if not valid_actions:
    #         return None  # No valid actions available
    #     if np.random.rand() <= self.epsilon:  # Exploration: choose randomly from valid actions
    #         return random.choice(valid_actions)
    #     act_values = self.model.predict(state)  # Exploitation: choose the best valid action
    #     return valid_actions[np.argmax([act_values[0][a] for a in valid_actions])]



    def act(self, state, suitable_segments):
        import math
        """
        根据当前状态选择动作。
        state: 当前环境状态
        suitable_segments: 当前胎位适合的分段索引列表
        """
        # 注意：这里不能直接使用env，因为env不在这个方法的作用域内
        # 我们需要通过其他方式获取分段信息
        # 暂时简化实现，只从suitable_segments中选择
        if not suitable_segments:
            return None
        if np.random.rand() <= self.epsilon:
            # 探索：随机选择一个适合的分段
            return random.choice(suitable_segments)
        else:
            # 利用：选择预期奖励最高的适合分段
            state = torch.tensor(state, dtype=torch.float).to(self.device)
            q_values = self.model(state)
            q_values = q_values[0][suitable_segments]  # 只考虑适合分段的Q值
            return suitable_segments[np.argmax(q_values.cpu().detach().numpy())]  #suitable_segments[选出其中的最大值对应的索引]

    # def replay(self, batch_size):
    #     """从记忆回放缓冲区中采样并训练模型"""
    #     print("开始训练了")
    #     minibatch = random.sample(self.memory, batch_size)
    #     for state, action, reward, next_state, done in minibatch:
    #         # 打印 next_state 的数据类型和形状
    #         # print(f"next_state dtype: {next_state.dtype}")
    #         # print(f"next_state shape: {next_state.shape}")
    #         target = reward
    #         if not done:
    #             target = reward + self.gamma * np.amax(self.model.predict(next_state)[0])
    #         target_f = self.model.predict(state)
    #         target_f[0][action] = target
    #         self.model.fit(state, target_f, epochs=1, verbose=0)
    #     if self.epsilon > self.epsilon_min:  # 衰减探索率
    #         self.epsilon *= self.epsilon_decay
    #双层网络（目标网络和当前网络）
    def replay(self, batch_size):
        """从记忆回放缓冲区中采样并训练模型"""

        print("开始训练了")
        minibatch = random.sample(self.memory, batch_size)
        for state, action, reward, next_state, done in minibatch:

            state = torch.tensor(state, dtype=torch.float32).to(self.device)
            action = torch.tensor(action, dtype=torch.long).to(self.device)
            reward = torch.tensor(reward, dtype=torch.float32).to(self.device)
            next_state = torch.tensor(next_state, dtype=torch.float32).to(self.device)
            done = torch.tensor(done, dtype=torch.float32).to(self.device)
            # 计算目标Q值
            target = reward
            if not done:
                target = reward + self.gamma * torch.max(self.target_model(next_state).detach(), 1)[0]
                # target = reward + self.gamma * np.amax(self.target_model.predict(next_state)[0])
            target_f = self.model(state)
            target_f = target_f[0][action].view(-1)
            target = target.view(-1)

            # 计算损失
            loss = F.mse_loss(target_f, target)

            # 更新模型权重
            self.optimizer.zero_grad()
            loss.backward()
            self.optimizer.step()

        if self.epsilon > self.epsilon_min:  # 衰减探索率
            self.epsilon *= self.epsilon_decay

    def load(self, name):
        """4 加载模型权重"""
        self.model.load_state_dict(torch.load(name))
        self.target_model.load_state_dict(torch.load(name))
        # self.model.load_weights(name)
        # self.target_model.load_weights(name)

    def save(self, name):
        """保存模型权重"""
        torch.save(self.model.state_dict(), name)

# 调度环境类
class SchedulingEnvironment(SchedulingSystem):
    def __init__(self, segments, mold_positions, mysql_input=None):
        super().__init__(segments, mold_positions)  # 调用父类的构造函数     
        # print(dir(self))  # 检查是否包含 'is_match' 方法
        self.segments = segments  # 所有分段
        self.mold_positions = mold_positions  # 所有胎位
        self.state_size = self._get_state_size()  # 状态空间的维度
        self.action_size = self._get_action_size()  # 动作空间的维度
        self.current_time = 0  # 当前时间
        self.mysql_input = mysql_input  # MySQL数据库连接
        self.reset()
        self.coef_of_variation_history = []
        self.max_makespan = float("inf")
        # self.standard_time = earliest_start_time



    def _get_state_size(self):
        """计算状态空间的维度"""
        # 每个分段的特征：长度、宽度、重量、类型、最早开始时间、最晚开始时间
        segment_features = 9
        # 每个胎位的特征：长度、宽度、承载能力、类型、上次完成时间
        position_features = 6
        return len(self.segments) * segment_features + len(self.mold_positions) * position_features

    def _get_action_size(self):
        """计算动作空间的维度"""
        # 将胎位按类型分组，减少动作空间
        return len(self.segments)

    def reset(self):
        """重置环境状态"""
        self.current_time = 0
        for segment in self.segments:
            segment.scheduled_start = None
            segment.scheduled_finish = None
            segment.mold_position = None
        for position in self.mold_positions:
            position.occupied = False
            position.last_finish_time = self.standard_time - timedelta(1)
            position.current_value = 0
            position.record = []  # 初始化 record 列表

        self.scheduled_segments = []
        return self._get_state()

    def get_suitable_segments(self, position, segments):
        """
        根据胎位的约束条件，找出所有适合的分段。
        position: 胎位对象
        return: 适合的分段索引列表
        """
        suitable_segments = []
        for i, segment in enumerate(segments):
            start_time = self.find_start_time(segment, position)
            if segment.scheduled_start is None and self.match(start_time,segment, position):
                suitable_segments.append(i)
        return suitable_segments
    def calculate_urgency_level(self, segment, nat, lead_time_factor=0.2):
        # 分段的时间窗口
        est = (segment.earliest_start - self.standard_time).days
        lst = (segment.latest_start - self.standard_time).days
        nat = (nat - self.standard_time).days + 1

        # 计算提前量LT
        lt = lead_time_factor * (lst - est)

        # 计算改进的紧急程度指标UL
        if lst != est:
            ul = (nat - (est - lt)) / (lst - est)
        else:
            ul = 10 # 如果时间窗口为0，紧急程度设为-2
        return ul

    def _get_state(self):
        """获取当前状态"""
        state = []
        min_nat = self.standard_time
        for position in self.mold_positions:
            if position.last_finish_time is not None:
                min_nat = min(position.last_finish_time, min_nat)

        for segment in self.segments:
            # 计算紧急程度指标
            if segment.latest_start is not None and segment.earliest_start is not None:
                est = (segment.earliest_start - self.standard_time).days
                lst = (segment.latest_start - self.standard_time).days
                ct = segment.earliest_produced
                urgency_level = self.calculate_urgency_level(segment, min_nat, lead_time_factor=0.2) if segment.scheduled_start is None else -2  #表示已经加工过的不紧急
            else:
                urgency_level = -2  # 如果没有时间窗口信息，则默认不紧急

            state.extend([
                segment.length, segment.width, segment.weight,
                1 if segment.shape == '平' else 0,
                (segment.earliest_start - self.standard_time).days if segment.earliest_start is not None else -1,
                (segment.latest_start - self.standard_time).days if segment.latest_start is not None else -1,
                segment.output_value,
                1 if segment.scheduled_start is not None else 0,
                urgency_level  # 紧急程度指标
            ])

        for position in self.mold_positions:
            state.extend([
                position.length, position.width, position.load_capacity,
                1 if position.placement_type == '平' else 0,
                (position.last_finish_time - self.standard_time).days,
                position.current_value
                ]
            )

        #
        # state = []
        # for segment in self.segments:
        #     state.extend([
        #         segment.length, segment.width, segment.weight,
        #         1 if segment.shape == '平' else 0,
        #         (segment.scheduled_start - self.standard_time).days if segment.scheduled_start is not None else -1,
        #         (segment.scheduled_finish - self.standard_time).days if segment.scheduled_finish is not None else -1
        #     ])
        # for position in self.mold_positions:
        #     state.extend([
        #         position.length, position.width, position.load_capacity,
        #         1 if position.placement_type == '平' else 0,
        #         (position.last_finish_time - self.standard_time).days
        #     ])
        # 确保 state 是数值型数据
        state = np.array(state, dtype=np.float32)
        # print(f"State shape: {state.shape}")
        # print(f"State dtype: {state.dtype}")
        return np.reshape(state, [1, self.state_size])


    def prioritize_segments(self):
        # Example: Prioritize by earliest start time, then by building period
        return sorted(self.segments, key=lambda s: (s.earliest_start, s.building_period))


    def _get_valid_actions(self, segment):
        """Calculate valid actions (mold positions) for the given segment."""
        valid_actions = []
        for idx, position in enumerate(self.mold_positions):
            if (not position.occupied and
                segment.shape == position.placement_type and
                segment.length <= position.length and
                segment.width <= position.width and
                segment.weight <= position.load_capacity):
                valid_actions.append(idx)
        return valid_actions

    def step(self, position, action):
        """
        执行动作并返回新的状态、奖励和是否完成的标志。
        """
        # 1. 获取当前分段

        # 2. 获取对应的胎位
        if action is not None:
            segment = self.segments[action]  # 根据动作选择胎位
            start_time = self.find_start_time(segment, position)
            # 3. 判断胎位是否有效
            # if position is not None and not self.match(start_time,segment, position):
            #     position = None  # 如果胎位不匹配，设置为无效
            # 5. 更新分段和胎位的状态
            if position is not None:
                # 分配分段到胎位
                segment.scheduled_start = self.find_start_time(segment, position)
                segment.scheduled_finish = segment.scheduled_start + timedelta(days=segment.building_period-1)
                segment.mold_position = position
                self.scheduled_segments.append(segment)

                # 更新胎位的状态
                position.occupied = True
                position.last_finish_time = segment.scheduled_finish
                position.current_value += segment.output_value

                position.record.append(action)
                current_month = segment.scheduled_start.month
                current_year = segment.scheduled_start.year
                # 更新每个月每个位置的分段数

                if hasattr(self, 'segemnt_num_dict'):
                    self.segemnt_num_dict[(current_year, current_month)] += 1
        else:
            position = None  # 无法分配到任何胎位

        # 4. 计算奖励
        reward = self._calculate_reward(segment, position) + self.calculate_global_reward()
        self.current_time += 1

        # 7. 检查是否完成所有分段的调度
        done = all(seg.scheduled_start is not None for seg in self.segments)

        # 8. 获取新的状态
        next_state = self._get_state()

        return next_state, reward, done


    def _choose_best_mold_position(self, valid_actions):
        """Choose the best mold position from valid options."""
        # Example: Choose the mold position with the earliest last_finish_time
        best_position = None
        best_time = float('inf')
        for idx in valid_actions:
            position = self.mold_positions[idx]
            if position.last_finish_time < best_time:
                best_position = position
                best_time = position.last_finish_time
        return best_position

    def _calculate_reward(self, segment, position):
        reward = 0

        # # 时间窗口奖励
        # if segment.scheduled_start is not None:
        #     # if segment.earliest_start <= segment.scheduled_start <= segment.latest_start:
        #     #     reward += 40  # 在时间窗口内完成
        #     # else:
        #     #     reward -= 3  # 超出时间窗口
        #     # if segment.urgency_level and segment.urgency_level < 0.2:  # 紧急分段
        #         # reward += 10  # 紧急分段成功分配
        #     # if segment.urgency_level:  # 紧急分段
        #     #     reward = segment.urgency_level
        #     reward = 10 * (segment.latest_start - segment.scheduled_start).days  # 时间窗口奖励
        self.update_monthly_std_segments()
        std_deviation = self.monthly_std_segments

        # 计算产值差异奖励
        reward += (-0.5 * std_deviation)  # 产值差异奖励

        #
        # values = []
        # for position in self.mold_positions:
        #     cur_value = 0
        #     for segment_idx in position.record:
        #         segment = self.segments[segment_idx]
        #         cur_value += segment.building_period
        #     values.append(cur_value)
        #
        # # values = [position.current_value / position.area for position in self.mold_positions]
        # # 产值差异奖励
        # # values = [position.current_value/ position.area for position in self.mold_positions]
        # average_value = sum(values) / len(values)
        # variance = sum((v - average_value) ** 2 for v in values) / len(values)
        # std_deviation = variance ** 0.5
        # reward += (-0.5 * std_deviation)  # 产值差异奖励
        # coefficient_of_variation = std_deviation / average_value if average_value != 0 else 0
        #
        # self.coef_of_variation_history.append(coefficient_of_variation)
        # if len(self.coef_of_variation_history) > 10:
        #     self.coef_of_variation_history.pop(0)
        # avg_coef_of_variation = sum(self.coef_of_variation_history) / len(self.coef_of_variation_history)
        # reward += 100 / (1 + avg_coef_of_variation)  # 产值差异奖励

        # if avg_coef_of_variation < 0.3:  # 假设平均变异系数小于0.1为合理范围
        #     reward += 40  # 产值分布均衡
        # elif avg_coef_of_variation < 0.4:
        #     reward += 30  # 产值分布较均衡
        # else:
        #     reward -= 10  # 产值分布不均衡，但给予较小的惩罚

        # if position is None:
        #     reward -= 30  # 未分配到胎位，给予较小的惩罚

        return reward

    def calculate_global_reward(self):
        """
        计算全局奖励（在 episode 结束时调用）。
        """
        # 动态调整 max_makespan
        current_makespan = max([seg.scheduled_finish for seg in self.segments if seg.scheduled_finish is not None],
                               default=0)
        if current_makespan != 0:
            current_makespan = -(current_makespan - self.standard_time).days

        # 如果当前makespan持续低于max_makespan，适当降低max_makespan
        if current_makespan < self.max_makespan * 0.8:
            self.max_makespan = current_makespan / 0.8

        # 归一化 makespan 惩罚
        makespan_penalty = - (current_makespan / self.max_makespan) * 20  # 归一化 makespan 惩罚
        # global_reward = makespan_penalty
        global_reward = 0

        return global_reward




    def reschedule_segments(self):
        for position in self.mold_positions:
            current_segments = position.record
            sorted_current_segments = sorted(current_segments, key=lambda x: self.segments[x].latest_start)
            cur_time = self.standard_time
            for i, segment_idx in enumerate(sorted_current_segments):
                segment = self.segments[segment_idx]
                segment.scheduled_start = max(cur_time, segment.earliest_start)
                cur_time = segment.scheduled_start + timedelta(days =segment.building_period)
                segment.scheduled_finish = cur_time - timedelta(days=1)

    def save_scheduling_result_to_django(self, task_name, description, algorithm_type, rule, 
                                        total_segments, scheduled_segments, abnormal_segments, 
                                        max_makespan, max_finish_time, result_file_path=None):
        """
        保存调度结果到Django的SchedulingResult模型
        """
        global SchedulingResult, UploadedFile, django_available
        
        # 检查Django是否可用
        if not django_available or SchedulingResult is None or UploadedFile is None:
            print("❌ Django模型不可用，跳过保存到Django数据库")
            return None
            
        try:
            print("🔄 开始保存到Django数据库...")
    
            # 创建或获取相关的文件记录
            mold_file = None
            segment_file = None
            init_position_file = None
            
            # 尝试获取最近的相关文件记录
            try:
                mold_file = UploadedFile.objects.filter(file_type='mold').order_by('-uploaded_at').first()
                segment_file = UploadedFile.objects.filter(file_type='segment').order_by('-uploaded_at').first()
                init_position_file = UploadedFile.objects.filter(file_type='init_position').order_by('-uploaded_at').first()
                print(f"📁 找到文件记录: mold={mold_file}, segment={segment_file}, init={init_position_file}")
            except Exception as e:
                print(f"⚠️ 获取文件记录时出错: {e}")

            # 创建调度结果记录
            scheduling_result = SchedulingResult.objects.create(
                name=task_name,
                description=description,
                mold_file=mold_file,
                segment_file=segment_file,
                init_position_file=init_position_file,
                algorithm_type=algorithm_type,
                rule=rule,
                total_segments=total_segments,
                scheduled_segments=scheduled_segments,
                abnormal_segments=abnormal_segments,
                max_makespan=max_makespan,
                max_finish_time=max_finish_time,
                result_file_path=result_file_path,
                status='completed',
                started_at=datetime.now(),
                completed_at=datetime.now()
            )
            
            print(f"✅ 调度结果已保存到Django数据库，ID: {scheduling_result.id}")
            return scheduling_result.id
            
        except Exception as e:
            print(f"❌ 保存调度结果到Django失败: {e}")
            import traceback
            traceback.print_exc()
            return None


def save_training_results_to_mysql(mysql_input, seed_one, seg, makespan_history, reward_history, epsilon_history, load_balance_history, std_segments_history, episodes):
    """
    将训练结果保存到MySQL数据库而不是输出Excel和图片
    """
    try:
        print("🔄 开始保存训练结果到MySQL数据库...")

        # 检查MySQL连接
        if not mysql_input:
            print("❌ MySQL连接对象为空")
            return False
            
        if not hasattr(mysql_input, 'save_training_results'):
            print("❌ MySQL连接对象缺少save_training_results方法")
            return False

        # 准备训练结果数据
        training_data = []
        for i in range(len(makespan_history)):
            training_data.append({
                'episode': i + 1,
                'makespan': makespan_history[i],
                'reward': reward_history[i],
                'epsilon': epsilon_history[i],
                'load_balance': load_balance_history[i],
                'std_segments': std_segments_history[i] if i < len(std_segments_history) else 0
            })
        
        print(f"📊 准备保存 {len(training_data)} 条训练记录")
        
        # 保存训练结果到MySQL
        save_success = mysql_input.save_training_results(
            seed=seed_one,
            segments_count=len(seg),
            episodes=episodes,
            training_data=training_data
        )
        
        if save_success:
            print("✅ 训练结果已保存到MySQL数据库")
            return True
        else:
            print("❌ 训练结果保存失败")
            return False
            
    except Exception as e:
        print(f"❌ 保存训练结果到MySQL失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def get_suitable_mold_positions(enviroment, positions, segment):
    """
    根据胎位的约束条件，找出所有适合的分段。
    position: 胎位对象
    return: 适合的分段索引列表
    """

    suitable_mold_positions = []
    for i, position in enumerate(positions):
        start_time = enviroment.find_start_time(segment, position)
        if segment.scheduled_start is None and enviroment.match(start_time, segment, position):
            suitable_mold_positions.append(position)
    return suitable_mold_positions

def get_sample_data(environment, segments, positions, seg_size, pos_size, seed=None):
    """从对象列表中抽样，保持类型分布"""
    from collections import defaultdict

    # 按类型分类分段
    seg_by_type = defaultdict(list)
    for seg in segments:
        seg_by_type[seg.shape].append(seg)

    # 分层抽样分段
    sampled_segments = []
    for seg_type, seg_list in seg_by_type.items():
        # 按比例抽取
        sample_size = max(1, int(seg_size * len(seg_list) / len(segments)))
        sampled_segments.extend(random.sample(seg_list, sample_size))

    # 补充随机样本
    if len(sampled_segments) < seg_size:
        remaining = [s for s in segments if s not in sampled_segments]
        sampled_segments.extend(random.sample(remaining, seg_size - len(sampled_segments)))
        # 筛选匹配的胎位
    sampled_positions = []
    all_valid_positions_positions = []
    for seg in sampled_segments:
        valid_positions = get_suitable_mold_positions(environment, positions, seg)
        if valid_positions:
            all_valid_positions_positions.extend(valid_positions)
            sub_sampled_positions = random.sample(valid_positions, 1)  #最小要有一个胎位
            sampled_positions.extend(sub_sampled_positions)
        else:
            # 如果没有匹配的胎位，则随机选择一个胎位
            sub_sampled_positions = random.sample(positions, 1)
            sampled_positions.extend(sub_sampled_positions)
    cur_num = len(set(sampled_positions))
    if cur_num < pos_size:
        remaining_positions = [p for p in positions if p not in all_valid_positions_positions]
        if len(remaining_positions) >= pos_size - cur_num:
            sampled_positions.extend(random.sample(remaining_positions, pos_size - cur_num))
        else:
            # 如果剩余位置也不足，则重复使用剩余位置
            sampled_positions.extend(remaining_positions * (pos_size - cur_num))
            sampled_positions = sampled_positions[:pos_size]  # 确保不超过需要的大小
        # remaining_positions = random.sample(remaining_positions, pos_size - cur_num)
        # sampled_positions.extend(remaining_positions)
    else:
        sampled_positions = random.sample(sampled_positions, pos_size)
    # 随机打乱顺序
    random.shuffle(sampled_segments)
    return sampled_segments, sampled_positions


if __name__ == "__main__":

    # 读取分段和胎位信息
    full_segments, full_positions, earliest_start_time = input_info_from_mysql()
    print(f"分段的数量是{len(full_segments)},胎位的数量是{len(full_positions)}")
    # earliest_start_time = min(segment.earliest_start for segment in segments)  #识别分段中的最小的最早开始时间

    # 创建MySQL连接
    mysql_input = MySQLInput()
    mysql_input.connect()
    
    # 检查数据库表结构
    print("🔍 检查DQN数据库表结构...")
    try:
        from check_dqn_tables import create_dqn_tables
        if create_dqn_tables():
            print("✅ DQN数据库表检查完成")
        else:
            print("❌ DQN数据库表检查失败，但继续运行")
    except ImportError:
        print("⚠️ 无法导入check_dqn_tables模块，跳过表结构检查")
    except Exception as e:
        print(f"⚠️ 数据库表检查时出错: {e}")
    
    # 重置数据库中的调度数据
    mysql_input.reset_scheduling_data()
    
    env = SchedulingEnvironment(full_segments, full_positions, mysql_input)
    # env = SchedulingEnvironment(seg_sample, pos_sample)
    env.reset()
    state_size = env.state_size
    action_size = env.action_size
    agent = DQNAgent(state_size, action_size)

    # # # 加载之前保存的模型权重
    # pre_trained_model_path = 'EnhanceDQN数据导出/模型/872_seed43_segment_final_model_20250703_1450.pth'
    # agent.load(pre_trained_model_path)

    # agent = DQNAgent(state_size, action_size)

    env.segments.sort(key=lambda x: x.earliest_start)

    model = agent.model
     # 保存模型结构
    # torch.save(model, 'EnhanceDQN数据导出/模型/model_structure.pth')

    #      # 保存模型结构
    # torch.save(model, 'EnhanceDQN数据导出/模型/872_seed43_segment_final_model_20250630_1625.pth')

    # 训练参数
    # episodes = 1000 # 减少训练周期
    episodes = 3  # 增加到3轮，这样可以触发保存条件
    batch_size = 128

    makespan_history = []  # 记录最大完工时间
    std_value_history = []  # 记录产值均衡
    reward_history = []  # 记录平均奖励
    epsilon_history = []  # 记录探索率
    best_makespan_episode = []
    best_std_dev_velue_episode = []
    std_segments_history = []
    best_std_segments_episode = []
    best_monthly_std_segments_episode = []

    best_makespan_episode_one = None
    best_makespan = datetime(2030, 4, 20)  #给一个较大的值
    best_std_dev_velue = float('inf')
    best_std_dev_velue_episode_one = None
    best_monthly_std_segments = float('inf')
    best_monthly_std_segments_episode_one = None

    num = 0 #训练数据保存次数

    seed_one = 43
    seg_sample = full_segments
    
    # 初始化Django结果ID变量
    django_result_id = None

    # 训练过程
    for e in range(episodes):
        if (e + 1) % 5 == 0:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            model_dir = 'EnhanceDQN_data_export/models'
            if not os.path.exists(model_dir):
                os.makedirs(model_dir)
            model_path = f'{model_dir}/{timestamp}_{len(seg_sample)}model_epoch_{e + 1}.pth'
            torch.save(model.state_dict(), model_path)
        state = env.reset()
        state = np.reshape(state, [1, env.state_size])
        total_reward = 0
        done = False

        # 按照胎位的空闲时间排序
        unavailable_position = set()
        while not done:
            # 按照胎位的空闲时间排序，并过滤掉不可用的胎位
            sorted_positions = sorted(range(len(env.mold_positions)),
                                      key=lambda x: (env.mold_positions[x].current_value,env.mold_positions[x].last_finish_time, env.mold_positions[x].area))
            available_positions = [pos for pos in sorted_positions if pos not in unavailable_position]

            if not available_positions:
                # 如果没有可用的胎位，结束当前 episode
                done = True
                print("No available positions. Ending episode.")
                break

            # 从可用的胎位中选择第一个胎位
            position_idx = available_positions[0]
            position = env.mold_positions[position_idx]

            # if position.occupied:
            #     continue  # 跳过已占用的胎位

            # 获取当前胎位适合的分段索引
            suitable_segments = env.get_suitable_segments(position, env.segments)
            print("找完可行域了")
            # 代理选择分段
            action = agent.act(state, suitable_segments)
            if action is None:
                unavailable_position.add(position_idx)
                continue
            # 执行动作，获取下一个状态、奖励和完成标志
            next_state, reward, done = env.step(env.mold_positions[position_idx], action)
            next_state = np.reshape(next_state, [1, env.state_size])
            print("已经进入下一个状态")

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

        # env.reschedule_segments()  # 重新安排分段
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
        if makespan_time > 0:
            daily_values = [sum(seg.length * seg.width * seg.building_period/(position.area * makespan_time) for seg in env.segments if seg.mold_position == position) for position in
                            env.mold_positions]
            std_value = np.std(daily_values)
        else:
            std_value = 0
        std_value_history.append(std_value)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        env.update_monthly_std_segments()
        std_segments_history.append(env.monthly_std_segments)
        
        # 保存训练进度到MySQL（而不是导出Excel）
        print(f"🔄 保存第 {e + 1} 轮训练进度到MySQL...")
        if mysql_input and hasattr(mysql_input, 'save_training_progress'):
            mysql_input.save_training_progress(
                episode=e + 1,
                total_episodes=episodes,
                seed=seed_one,
                segments_count=len(seg_sample),
                makespan=makespan,
                reward=total_reward / (env.current_time + 1),
                epsilon=agent.epsilon,
                std_value=std_value,
                monthly_std_segments=env.monthly_std_segments
            )

        # 选择最佳轮次
        if makespan < best_makespan:
            best_makespan = makespan
            best_makespan_episode_one = e
        best_makespan_episode.append(best_makespan_episode_one)

        if std_value < best_std_dev_velue:
            best_std_dev_velue = std_value
            best_std_dev_velue_episode_one = e
        best_std_dev_velue_episode.append(best_std_dev_velue_episode_one)

        if env.monthly_std_segments < best_monthly_std_segments:
            best_monthly_std_segments = env.monthly_std_segments
            best_monthly_std_segments_episode_one = e
        best_monthly_std_segments_episode.append(best_monthly_std_segments_episode_one)

        # 如果记忆回放缓冲区中有足够的数据，开始训练
        if len(agent.memory) > batch_size:
            agent.replay(batch_size)

        # 每个 episode 结束后打印信息
        print(f"Episode {e + 1} finished")
        print(f"Episode: {e + 1}/{episodes}, Makespan: {makespan}, Epsilon: {agent.epsilon:.2f}")

        if (e + 1) % 10 == 0:  # 每隔一定数量的 episode 更新目标网络
            agent.update_target_model()
            print(f"Updated target model at episode {e + 1}")

        if (e+1)%3 == 0 or e == episodes-1:  # 每3轮保存一次，或者最后一轮
            # 保存训练结果到MySQL（而不是导出Excel）
            print(f"🔄 保存第 {e+1} 轮训练结果到MySQL...")
            
            # 检查MySQL连接和必要的数据
            if mysql_input and hasattr(mysql_input, 'save_batch_training_results'):
                try:
                    # 准备数据，确保所有历史数据都存在
                    print(f"📊 准备保存数据: batch_num={num + 1}, seed={seed_one}, segments={len(seg_sample)}")
                    print(f"📊 数据长度: makespan={len(makespan_history)}, reward={len(reward_history)}, epsilon={len(epsilon_history)}")
                    
                    # 调用保存方法
                    save_success = mysql_input.save_batch_training_results(
                        batch_num=num + 1,
                        seed=seed_one,
                        segments_count=len(seg_sample),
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
                    
                    if save_success:
                        num += 1
                        print(f"✅ 第 {e+1} 轮训练结果已保存到MySQL，批次号: {num}")
                    else:
                        print(f"❌ 第 {e+1} 轮训练结果保存失败")
                        
                except Exception as save_error:
                    print(f"❌ 保存第 {e+1} 轮训练结果时出错: {save_error}")
                    import traceback
                    traceback.print_exc()
            else:
                print(f"⚠️ MySQL连接不可用或缺少save_batch_training_results方法")

        # # 最后保存最终的模型参数
        # final_model_path = f'{len(seg_sample)}_segment_final_model_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pth'
        # torch.save(model.state_dict(), final_model_path)
        # print(f"最终模型参数已保存到 {final_model_path}")
        #
        #
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        # 最后保存最终的模型参数
        model_dir = 'EnhanceDQN_data_export/models'
        if not os.path.exists(model_dir):
            os.makedirs(model_dir)
        final_model_path = f'{model_dir}/{len(seg_sample)}_seed{seed_one}_segment_final_model_{timestamp}.pth'
        torch.save(model.state_dict(), final_model_path)
        print(f"最终模型参数已保存到 {final_model_path}")

    # 保存最终训练结果到MySQL（而不是导出Excel和图片）
    print("🔄 保存最终训练结果到MySQL...")
    try:
        save_success = save_training_results_to_mysql(
            mysql_input=mysql_input,
            seed_one=seed_one,
            seg=seg_sample,
            makespan_history=makespan_history,
            reward_history=reward_history,
            epsilon_history=epsilon_history,
            load_balance_history=std_value_history,
            std_segments_history=std_segments_history,
            episodes=episodes
        )
        
        if save_success:
            print("✅ 最终训练结果已保存到MySQL")
        else:
            print("❌ 最终训练结果保存失败")
            
    except Exception as e:
        print(f"❌ 保存最终训练结果时出错: {e}")
        import traceback
        traceback.print_exc()
    
    # 保存调度结果到数据库
    if mysql_input:
        scheduled_segments = sum(1 for seg in env.segments if seg.scheduled_start is not None)
        abnormal_segments = len(env.segments) - scheduled_segments
        max_finish_time = max([seg.scheduled_finish for seg in env.segments if seg.scheduled_finish is not None], default=earliest_start_time)
        
        # 保存到MySQL数据库
        mysql_input.save_scheduling_result(
            task_name=f"DQN调度任务_{len(seg_sample)}分段",
            description=f"使用DQN算法对{len(seg_sample)}个分段进行调度",
            algorithm_type="DQN",
            rule="DQN强化学习",
            total_segments=len(env.segments),
            scheduled_segments=scheduled_segments,
            abnormal_segments=abnormal_segments,
            max_makespan=(max_finish_time - earliest_start_time).days,
            max_finish_time=max_finish_time,
            result_file_path=f"EnhanceDQN_data_export/data/{len(seg_sample)}_segments_episode_{e + 1}_{timestamp}.xlsx"
        )
    
        # 保存到Django数据库
        print(f"\n🔄 尝试保存到Django数据库...")
        current_django_result_id = env.save_scheduling_result_to_django(
            task_name=f"DQN调度任务_{len(seg_sample)}分段",
            description=f"使用DQN算法对{len(seg_sample)}个分段进行调度，训练轮次：{episodes}，种子：{seed_one}",
            algorithm_type="DQN",
            rule="DQN强化学习",
            total_segments=len(env.segments),
            scheduled_segments=scheduled_segments,
            abnormal_segments=abnormal_segments,
            max_makespan=(max_finish_time - earliest_start_time).days,
            max_finish_time=max_finish_time,
            result_file_path=f"EnhanceDQN_data_export/data/{len(seg_sample)}_segments_episode_{e + 1}_{timestamp}.xlsx"
        )
        
        # 更新全局的django_result_id
        if current_django_result_id:
            django_result_id = current_django_result_id
            print(f"✅ Django数据库保存成功，结果ID: {django_result_id}")
        else:
            print("❌ Django数据库保存失败")
    
    # 保存最终调度结果到MySQL（而不是导出Excel）
    print("🔄 保存最终调度结果到MySQL...")
    if mysql_input and hasattr(mysql_input, 'save_final_scheduling_result'):
        mysql_input.save_final_scheduling_result(
            seed=seed_one,
            segments_count=len(seg_sample),
            episodes=episodes,
            final_makespan=makespan,
            final_reward=total_reward / (env.current_time + 1),
            final_epsilon=agent.epsilon,
            final_std_value=std_value,
            final_monthly_std_segments=env.monthly_std_segments
        )

    # 显示结果
    try:
        env.display_results()
        
        # 保存display_results()的详细信息到Django数据库
        if django_result_id and django_available:
            print(f"🔄 保存调度详情到Django数据库...")
            print(f"📊 Django结果ID: {django_result_id}")
            print(f"📊 总分段数: {len(env.segments)}")
            
            try:
                # 尝试不同的导入路径
                try:
                    from backend.app.services.scheduling_detail_service import save_display_results_to_database
                    print("✅ 从 backend.app.services 导入成功")
                except ImportError:
                    from app.services.scheduling_detail_service import save_display_results_to_database
                    print("✅ 从 app.services 导入成功")
                
                # 获取已调度的分段和异常分段
                scheduled_segments = [seg for seg in env.segments if seg.scheduled_start is not None]
                abnormal_segments = [seg for seg in env.segments if seg.scheduled_start is None]
                
                print(f"📊 已调度分段数: {len(scheduled_segments)}")
                print(f"📊 异常分段数: {len(abnormal_segments)}")
                print(f"📊 胎位数: {len(env.mold_positions)}")
                
                # 打印一些分段信息用于调试
                if scheduled_segments:
                    print(f"🔍 第一个已调度分段: ID={getattr(scheduled_segments[0], 'id', 'Unknown')}, "
                          f"胎位={getattr(scheduled_segments[0], 'mold_position', 'None')}, "
                          f"开始时间={getattr(scheduled_segments[0], 'scheduled_start', 'None')}")
                
                # 保存详细信息到数据库
                save_success = save_display_results_to_database(
                    scheduling_result_id=django_result_id,
                    scheduled_segments=scheduled_segments,
                    abnormal_segments=abnormal_segments,
                    mold_positions=env.mold_positions
                )
                
                if save_success:
                    print(f"✅ 调度详情已保存到Django数据库")
                else:
                    print(f"❌ 调度详情保存失败")
                    
            except ImportError:
                print("⚠️ 无法导入scheduling_detail_service模块，跳过详细结果保存")
            except Exception as save_error:
                print(f"❌ 保存调度详情时出错: {save_error}")
                import traceback
                traceback.print_exc()
        else:
            print("⚠️ Django结果ID不可用，跳过详细结果保存")
            print(f"   - django_result_id: {django_result_id}")
            print(f"   - django_available: {django_available}")
            
    except Exception as e:
        print(f"⚠️ 显示结果时出错: {e}")
    
    # 关闭数据库连接
    if mysql_input:
        mysql_input.disconnect()
