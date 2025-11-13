
from graphviz import Digraph
import os

# 创建一个新的有向图
dot = Digraph(comment='知识工程系统构建流程')

# 添加节点
dot.node('A', '知识识别')
dot.node('B', '知识抽取')
dot.node('C', '知识存储')
dot.node('D', '知识组织')
dot.node('E', '知识共享')
dot.node('F', '知识推送')
dot.node('G', '知识创新')
dot.node('H', '权限管理')

# 添加边（连接）
dot.edges(['AB', 'BC', 'CD', 'DE', 'EF', 'FG', 'GH'])

# 获取桌面路径
desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")

# 渲染图形并保存到桌面
dot.render(os.path.join(desktop_path, 'knowledge_engineering_process'), format='png', view=False)
# 使用try-except来捕获可能的错误
try:
    # 确保输出目录存在
    os.makedirs(desktop_path, exist_ok=True)
    
    # 添加错误输出
    output_path = os.path.join(desktop_path, 'knowledge_engineering_process')
    dot.render(output_path, format='png', view=False)
    print(f"文件已保存到: {output_path}.png")
except Exception as e:
    print(f"生成图形时发生错误: {str(e)}")