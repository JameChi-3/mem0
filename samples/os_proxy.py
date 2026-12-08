import urllib.request
import os

# 清除可能存在的环境变量干扰（可选，用于测试）
# for key in list(os.environ):
#     if 'proxy' in key.lower():
#         del os.environ[key]

print("当前生效的代理:", urllib.request.getproxies())

