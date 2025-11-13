#!/usr/bin/env python3
"""
运行DeepBench测试的简单脚本
"""

import os
import subprocess
import sys

def main():
    # 设置API密钥
    api_key = "AIzaSyCxaUNsUN9I9aTJImYdlVIa22xLoeEBN9k"
    os.environ["GOOGLE_API_KEY"] = api_key

    print(f"设置API密钥: {api_key[:20]}...")
    print(f"当前工作目录: {os.getcwd()}")

    # 切换到脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    print(f"切换到目录: {os.getcwd()}")

    # 运行测试
    try:
        result = subprocess.run([sys.executable, "test_evaluation.py"],
                              capture_output=True, text=True, cwd=os.getcwd())

        print("测试输出:")
        print(result.stdout)

        if result.stderr:
            print("错误输出:")
            print(result.stderr)

        print(f"返回码: {result.returncode}")

    except Exception as e:
        print(f"运行测试时出错: {e}")

if __name__ == "__main__":
    main()
