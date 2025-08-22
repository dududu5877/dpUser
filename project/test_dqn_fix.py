#!/usr/bin/env python3
"""
测试DQN API修复
"""

import requests
import json
import time

def test_dqn_api():
    """测试DQN API"""
    print("=== 测试DQN API ===")
    
    url = "http://localhost:8000/api/dqn/"
    data = {
        "episodes": 1,  # 只测试1轮，快速验证
        "batch_size": 64,
        "seed": 43,
        "save_interval": 5
    }
    
    try:
        print(f"发送请求到: {url}")
        print(f"请求数据: {json.dumps(data, indent=2)}")
        
        response = requests.post(url, json=data, timeout=60)  # 1分钟超时
        
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✅ DQN API测试成功！")
                return True
            else:
                print(f"❌ DQN API返回错误: {result.get('message')}")
                return False
        else:
            print(f"❌ HTTP请求失败: {response.status_code}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ 请求超时")
        return False
    except requests.exceptions.ConnectionError:
        print("❌ 连接错误，请确保Django服务器正在运行")
        return False
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return False

def test_dqn_progress():
    """测试DQN训练进度查询"""
    print("\n=== 测试DQN训练进度查询 ===")
    
    url = "http://localhost:8000/api/dqn/progress/"
    params = {"seed": 43, "limit": 5}
    
    try:
        response = requests.get(url, params=params)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✅ DQN训练进度查询成功！")
                return True
            else:
                print(f"❌ 查询失败: {result.get('message')}")
                return False
        else:
            print(f"❌ HTTP请求失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return False

def main():
    """主测试函数"""
    print("开始测试DQN API修复...")
    print("=" * 50)
    
    # 等待服务器启动
    print("等待服务器启动...")
    time.sleep(3)
    
    # 测试DQN API
    dqn_success = test_dqn_api()
    
    # 测试训练进度查询
    progress_success = test_dqn_progress()
    
    # 输出结果
    print("\n" + "=" * 50)
    print("测试结果汇总:")
    print("=" * 50)
    print(f"DQN API测试: {'✅ 成功' if dqn_success else '❌ 失败'}")
    print(f"训练进度查询: {'✅ 成功' if progress_success else '❌ 失败'}")
    
    if dqn_success and progress_success:
        print("\n🎉 所有测试通过！DQN API修复成功。")
    else:
        print("\n⚠️ 部分测试失败，请检查错误信息。")

if __name__ == "__main__":
    main() 