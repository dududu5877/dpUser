#!/usr/bin/env python3
"""
API测试脚本
用于测试Django后端API是否正常工作
"""

import requests
import json
import time

# 基础URL
BASE_URL = "http://localhost:8000/api"

def test_dqn_algorithm():
    """测试DQN算法运行"""
    print("=== 测试DQN算法运行 ===")
    
    url = f"{BASE_URL}/dqn/"
    data = {
        "episodes": 3,
        "batch_size": 128,
        "seed": 43,
        "save_interval": 5
    }
    
    try:
        response = requests.post(url, json=data, timeout=300)  # 5分钟超时
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_dqn_progress():
    """测试DQN训练进度查询"""
    print("\n=== 测试DQN训练进度查询 ===")
    
    url = f"{BASE_URL}/dqn/progress/"
    params = {"seed": 43, "limit": 10}
    
    try:
        response = requests.get(url, params=params)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_segments_list():
    """测试分段列表查询"""
    print("\n=== 测试分段列表查询 ===")
    
    url = f"{BASE_URL}/segments/"
    params = {"page": 1, "page_size": 5}
    
    try:
        response = requests.get(url, params=params)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_mold_positions_list():
    """测试胎位列表查询"""
    print("\n=== 测试胎位列表查询 ===")
    
    url = f"{BASE_URL}/mold-positions/"
    params = {"page": 1, "page_size": 5}
    
    try:
        response = requests.get(url, params=params)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_create_segment():
    """测试创建分段"""
    print("\n=== 测试创建分段 ===")
    
    url = f"{BASE_URL}/segments/create/"
    data = {
        "ship_number": "TEST001",
        "block_number": "TEST_BLOCK001",
        "shape": "平",
        "type": "测试",
        "length": 10.5,
        "width": 8.2,
        "height": 3.0,
        "weight": 150.0,
        "area": 86.1,
        "base_start": "2025-01-01",
        "building_period": 30,
        "earliest_start": "2025-01-01",
        "latest_start": "2025-02-01",
        "output_value": 100000
    }
    
    try:
        response = requests.post(url, json=data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        return response.status_code == 201
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_create_mold_position():
    """测试创建胎位"""
    print("\n=== 测试创建胎位 ===")
    
    url = f"{BASE_URL}/mold-positions/create/"
    data = {
        "position_ID": "TEST_POS001",
        "length": 12.0,
        "width": 10.0,
        "height": 4.0,
        "area": 120.0,
        "load_capacity": 200.0,
        "placement_type": "平",
        "labor_team": "测试班组",
        "efficiency": 0.95
    }
    
    try:
        response = requests.post(url, json=data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        return response.status_code == 201
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def test_schedule_history():
    """测试调度历史查询"""
    print("\n=== 测试调度历史查询 ===")
    
    url = f"{BASE_URL}/schedule/history/"
    params = {"page": 1, "page_size": 5}
    
    try:
        response = requests.get(url, params=params)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"请求失败: {e}")
        return False

def main():
    """主测试函数"""
    print("开始API测试...")
    print(f"基础URL: {BASE_URL}")
    print("=" * 50)
    
    tests = [
        ("分段列表查询", test_segments_list),
        ("胎位列表查询", test_mold_positions_list),
        ("创建分段", test_create_segment),
        ("创建胎位", test_create_mold_position),
        ("调度历史查询", test_schedule_history),
        ("DQN训练进度查询", test_dqn_progress),
        ("DQN算法运行", test_dqn_algorithm),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n正在测试: {test_name}")
        try:
            success = test_func()
            results.append((test_name, success))
            if success:
                print(f"✅ {test_name} - 成功")
            else:
                print(f"❌ {test_name} - 失败")
        except Exception as e:
            print(f"❌ {test_name} - 异常: {e}")
            results.append((test_name, False))
        
        time.sleep(1)  # 避免请求过快
    
    # 输出测试结果汇总
    print("\n" + "=" * 50)
    print("测试结果汇总:")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{test_name}: {status}")
        if success:
            passed += 1
    
    print(f"\n总计: {passed}/{total} 个测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！API工作正常。")
    else:
        print("⚠️  部分测试失败，请检查Django服务器和数据库连接。")

if __name__ == "__main__":
    main() 