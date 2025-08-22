import pandas as pd
from datetime import datetime
from collections import defaultdict
import os

from rules_schedule import Segment, MoldPosition

#todo 增加动作的种类，使之能处理通用分段

class BuildMold:
    def __init__(self, mold_file_path):
        self.mold_file_path = mold_file_path
        self.mold_positions = self.read_mold_positions()

    def read_mold_positions(self):
        df = pd.read_excel(self.mold_file_path)
        
        # 过滤空行和无效数据
        df = df.dropna(subset=['胎位描述'])  # 删除胎位描述为空的记录
        df = df[df['胎位描述'].astype(str).str.strip() != '']  # 删除胎位描述为空的字符串记录
        
        mold_positions = []
        for index, row in df.iterrows():
            # 提取表头信息
            id = row["序号"]
            first_level_area = row["一级区域"]
            second_level_area = row['二级区域']
            position_ID = row["胎位编号"]
            description = row['胎位描述']
            length, width = map(float, row['尺寸'].split('*'))  # 假设尺寸格式为 "长度*宽度"
            load_capacity = row['起重能力(T)']
            height = row['高度限制(M)']
            labor_team = row['劳务队']
            designated_segment = row['指定分段']
            placement_type = row['分段类型']
            type = row['属性']
            area = length * width  # 计算投影面积

            # 创建胎位对象
            position = MoldPosition(
                id=id,
                first_level_area=first_level_area,
                second_level_area=second_level_area,
                position_ID=position_ID,
                description=description,
                length=length,
                width=width,
                load_capacity=load_capacity,
                height=height,
                labor_team=labor_team,
                designated_segment=designated_segment,
                placement_type=placement_type,
                type=type,
                area=area
            )
            # 添加到列表
            mold_positions.append(position)
            mold_positions.sort(key = lambda x: x.area)
        return mold_positions

    def get_mold_positions(self):
        return self.mold_positions

    def update_with_initial_positions(self, initial_positions):

        ("\n"
         "    使用初始胎位信息更新胎位对象\n"
         "    :param initial_positions: 初始胎位信息列表\n"
         "    ")
        for initial_pos in initial_positions:

            positions = self.get_mold_positions()
            for position in positions:
                if position.description == initial_pos.description:
                    # 更新胎位对象的属性
                    position.occupied = True
                    position.current_segment= initial_pos.segment_id
                    position.earliest_start_time = initial_pos.earliest_start_time
                    position.last_finish_time = initial_pos.last_finish_time
                    position.record.append(initial_pos.segment_id)
                    break


class InitialPosition(MoldPosition):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.ship_id = kwargs.get('ship_id')  # 船号
        self.ship_type = kwargs.get('ship_type')  # 船型
        self.segment_id = kwargs.get('segment_id')  # 分段号
        self.earliest_start_time = kwargs.get('earliest_start_time')  # 最早开工时间
        # self.location_name = kwargs.get('location_name')  # 场地名称
        # self.x = kwargs.get('x')  # 参考点横坐标
        # self.y = kwargs.get('y')  # 参考点纵坐标
        # self.envelope_angle = kwargs.get('envelope_angle')  # 包络转角
        # self.length = kwargs.get('length')  # 胎位长 (父类有）
        # self.width = kwargs.get('width')  # 胎位宽(父类有）
        # self.last_finish_time = kwargs.get('last_finish_time')  # 预期完工时间（父类有）
    @staticmethod
    def read_initial_positions(file_path):
        # 读取表格
        df = pd.read_excel(file_path)
        
        # 过滤空行和无效数据
        df = df.dropna(subset=['胎位描述'])  # 删除胎位描述为空的记录
        df = df[df['胎位描述'].astype(str).str.strip() != '']  # 删除胎位描述为空的字符串记录

        # 创建初始胎位对象列表
        initial_positions = []

        for index, row in df.iterrows():
            # 提取表头信息并存储到字典中
            position_data = {
                # 'id': row['胎位编号'],
                'ship_id': row['船号'],
                'ship_type': row['船型'],
                'segment_id': row['分段号'],
                # 'earliest_start_time': datetime.strptime(row['最早开工时间'], '%Y/%m/%d'),
                'earliest_start_time':row['最早开工时间'],
                'description': row['胎位描述'],
                # 'x': row['参考点横坐标'],
                # 'y': row['参考点纵坐标'],
                # 'envelope_angle': row['包络转角'],
                # 'length': row['胎位长'],
                # 'width': row['胎位宽'],
                # 'last_finish_time': datetime.strptime(row['预期完工时间'], '%Y/%m/%d')
                'last_finish_time': row['预期完工时间']
            }

            # 使用 **kwargs 创建初始胎位对象
            initial_position = InitialPosition(**position_data)

            # 添加到列表
            initial_positions.append(initial_position)

        return initial_positions



def read_segments(file_path):
    # 读取表格
    df = pd.read_excel(file_path)
    df.columns = df.columns.str.strip()  # 去除列名两端的空格
    df.columns = df.columns.str.replace(' ', '')  # 去除列名中的空格
    print("修正后的列名：", df.columns)  # 打印修正后的列名

    # 过滤空行和无效数据
    df = df.dropna(subset=['分段号'])  # 删除分段号为空的记录
    df = df[df['分段号'].astype(str).str.strip() != '']  # 删除分段号为空的字符串记录

    # 创建分段对象列表
    segments = []

    for index, row in df.iterrows():
        # 提取表头信息并存储到字典中
        segment_data = {
            'id': row['序号'],
            'ship_number': row.get('船号'),
            'block_number': row['分段号'],
            # 'first_level_make_area': row.get('一级制造区域'),
            # 'second_level_make_area': row.get('二级制造区域'),
            'shape': row.get('分段类型'),
            'type': row.get('分段类型'),
            'is_fixed': row.get('是否定置'),
            'length': row.get('长', 0),
            'width': row.get('宽', 0),
            'height': row.get('高度'),
            'weight': row.get('分段重量', 0),
            'base_start': row.get('上胎日期'),
            'building_period': row.get('胎位周期', 0),
            'output_value': row.get('分段产出', 0),
            'area': row.get('投影面积', 0),
            'earliest_start': row.get('最早开工时间'),
            'latest_start': row.get('最晚开工时间'),
            'demand_node': row.get('需求节点'),
            'scheduled_start': row.get('实际上胎时间'),
            'scheduled_finish': row.get('实际下胎时间'),
            'mold_position': row.get('分配的胎位'),
            'is_combined': row.get('是否组合', False),
            'combined_segments': row.get('组合分段', None),
            'paired_segment': row.get('成对分段', {}),
            'placement_type': row.get('可放置分段类型')
        }

        # 使用 **kwargs 创建分段对象
        segment = Segment(**segment_data)

        # 添加到列表
        segments.append(segment)

    return segments


def input_info():
    # 文件路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    position_file_path = os.path.join(current_dir,'数据导入/胎位信息.xlsx')
    # position_file_path = '数据导入/胎位信息.xlsx'
    if not os.path.exists(position_file_path):
        print(f"文件不存在：{position_file_path}")
    else:
        print("读取到了胎位信息文件")
    mold_position_class = BuildMold(position_file_path)
    mold_positions = mold_position_class.get_mold_positions()

    initial_position_file_path = os.path.join(current_dir,'数据导入/初始胎位信息.xlsx')
    if not os.path.exists(initial_position_file_path):
        print(f"文件不存在：{initial_position_file_path}")
    else:
        print("读取到了初始胎位信息文件")
    # 读取初始胎位信息
    initial_positions = InitialPosition.read_initial_positions(initial_position_file_path)
    #使用初始胎位信息更新Build中的胎位信息
    mold_position_class.update_with_initial_positions(initial_positions)
    #读取分段信息
    # segment_file_path = '数据导入/分段信息表.xlsx'
    segment_file_path = os.path.join(current_dir,'数据导入/小尺寸分段信息表.xlsx')
    if not os.path.exists(segment_file_path):
        print(f"文件不存在：{segment_file_path}")
    else:
        print("读取到了分段信息文件")
    segments = read_segments(segment_file_path)
    earliest_start_time = min(segment.earliest_start for segment in segments)  # 识别分段中的最小的最早开始时间
    print("读完分段了")
    return segments, mold_positions, earliest_start_time

if __name__ == "__main__":
    input_info()