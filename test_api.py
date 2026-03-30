#!/usr/bin/env python3
"""
测试DeepSeek API连接
"""

import os
import requests
import json

def test_deepseek_api(api_key):
    """测试DeepSeek API连接"""

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    # 尝试不同的API端点
    endpoints = [
        "https://api.deepseek.com/billing/usage",
        "https://api.deepseek.com/v1/usage",
        "https://api.deepseek.com/v1/billing",
        "https://api.deepseek.com/account/balance",
        "https://api.deepseek.com/user/balance"
    ]

    print("测试DeepSeek API连接...")
    print(f"API密钥: {'*' * min(8, len(api_key))}...")
    print()

    for endpoint in endpoints:
        print(f"尝试端点: {endpoint}")
        try:
            response = requests.get(endpoint, headers=headers, timeout=10)
            print(f"  状态码: {response.status_code}")

            if response.status_code == 200:
                print(f"  响应内容: {response.text[:200]}...")
                try:
                    data = response.json()
                    print(f"  JSON解析成功")
                    print(f"  响应结构: {json.dumps(data, indent=2)[:300]}...")
                    return endpoint, data
                except:
                    print(f"  响应不是JSON格式")
            elif response.status_code == 401:
                print(f"  错误: 未授权 (API密钥可能无效)")
            elif response.status_code == 404:
                print(f"  错误: 端点不存在")
            else:
                print(f"  错误: {response.text[:100]}")

        except requests.exceptions.RequestException as e:
            print(f"  网络错误: {e}")

        print()

    return None, None

def main():
    """主函数"""
    print("="*60)
    print("DeepSeek API连接测试")
    print("="*60)

    # 获取API密钥
    api_key = os.environ.get("DEEPSEEK_API_KEY")

    if not api_key:
        print("\n请提供DeepSeek API密钥:")
        api_key = input("API密钥: ").strip()

        if not api_key:
            print("错误: 必须提供API密钥")
            return

    # 测试API连接
    endpoint, data = test_deepseek_api(api_key)

    print("\n" + "="*60)
    if endpoint and data:
        print("✅ API连接测试成功!")
        print(f"可用端点: {endpoint}")
        print("\n建议的余额监控配置:")
        print(f"API端点: {endpoint}")
        print("根据响应结构调整监控程序的解析逻辑")
    else:
        print("❌ 无法找到可用的API端点")
        print("\n建议:")
        print("1. 检查API密钥是否正确")
        print("2. 查看DeepSeek官方文档获取正确的API端点")
        print("3. 联系DeepSeek技术支持")

if __name__ == "__main__":
    main()