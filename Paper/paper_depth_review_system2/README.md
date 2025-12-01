# Research Depth Level Assessment Tool (论文研究深度等级评估工具)

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![GitHub](https://img.shields.io/github/stars/vincent-yangyijie/paper-depth-review-system2)](https://github.com/vincent-yangyijie/paper-depth-review-system2)
[![GitHub](https://img.shields.io/github/forks/vincent-yangyijie/paper-depth-review-system2)](https://github.com/vincent-yangyijie/paper-depth-review-system2)

基于DRE-Bench认知层级框架的论文研究深度评估工具。通过人工智能技术，对学术论文进行多维度深度分析和量化评估。

**🏠 项目主页**: [https://github.com/vincent-yangyijie/paper-depth-review-system2](https://github.com/vincent-yangyijie/paper-depth-review-system2)

## 📋 功能特性

### 🎯 核心评估框架
本工具基于DRE-Bench认知层级框架，从四个维度对论文进行深度评估：

- **Level-1: 属性层级 (基本认知)** - 考察核心概念的定义、学科术语使用和基础认知水平
- **Level-2: 空间层级 (结构分析)** - 分析系统中各要素的关系、网络和动态变化
- **Level-3: 序列层级 (系统推演)** - 评估逻辑推理的完整性和论证框架的严谨性
- **Level-4: 概念层级 (范式创新)** - 衡量理论创新程度和对学科发展的引领价值

### 🤖 人工智能驱动
- 集成Google Gemini 2.0 Flash模型
- 自动文本提取和内容分析
- 智能评分和详细分析报告生成

### 📄 多格式支持
- 支持PDF文档处理（主要推荐）
- 支持纯文本文件(.txt/.md)
- 自动格式识别和内容提取

### 📊 报告输出
- 终端实时显示评估结果
- JSON格式评估报告保存
- HTML可视化报告（开发中）

## 🚀 安装说明

### 环境要求
- Python 3.7+
- Google Gemini API密钥

### 安装依赖

```bash
# 安装核心依赖
pip install google-generativeai

# 可选：安装PDF处理增强功能
pip install PyPDF2

# 可选：安装完整文档处理工具（如果您有相关模块）
# 工具会自动检测并使用已有的文档处理模块
```

### 获取API密钥
1. 访问[Google AI Studio](https://aistudio.google.com/)
2. 创建新的API密钥
3. 设置环境变量：
   ```bash
   export GEMINI_API_KEY="your_api_key_here"
   # 或
   export GOOGLE_API_KEY="your_api_key_here"
   ```

## 💡 使用方法

### 命令行使用

```bash
# 基本用法
python research_depth_evaluator.py paper.pdf

# 高级用法（提供元数据）
python research_depth_evaluator.py paper.pdf \
  --title "论文标题" \
  --author "作者姓名" \
  --field "研究领域" \
  --output-dir "results"

# 静默模式（仅输出结果文件）
python research_depth_evaluator.py paper.pdf --quiet
```

### 参数说明

| 参数 | 说明 | 示例 |
|------|------|------|
| `paper_path` | 论文文件路径（必需） | `paper.pdf` |
| `--title` | 论文标题 | `"智能优化制造研究"` |
| `--author` | 作者信息 | `"张三"` |
| `--field` | 研究领域 | `"人工智能"` |
| `--output-dir` | 输出目录 | `"my_results"` |
| `--quiet` | 静默模式 | - |

### Python API使用

```python
import asyncio
from research_depth_evaluator import ResearchDepthEvaluator

async def evaluate_paper():
    # 初始化评估器
    evaluator = ResearchDepthEvaluator(api_key="your_api_key")

    # 执行评估
    result = await evaluator.evaluate_paper_depth("path/to/paper.pdf")

    # 打印结果
    evaluator.print_evaluation_results(result)

    # 生成完整报告
    report_path = await evaluator.evaluate_and_generate_report(
        "path/to/paper.pdf",
        metadata={"title": "论文标题", "field": "研究领域"}
    )

# 运行评估
asyncio.run(evaluate_paper())
```

## 📊 评分标准详解

### Level-1: 属性层级 (1-5分)
- **1分**: 初步识别，能提及相关概念但定义模糊，不成系统
- **2分**: 基础描述，能正确描述核心概念，但缺乏深度分析
- **3分**: 清晰分类，能准确定义和区分关键概念，文献基础牢固
- **4分**: 系统整合，能系统化梳理概念体系，形成完整知识框架
- **5分**: 批判性界定，对关键概念提出创新性界定，具有颠覆性认知贡献

### Level-2: 空间层级 (1-5分)
- **1分**: 要素罗列，仅能识别系统组成，未阐明内在关联
- **2分**: 简单关联，能识别基础的要素关系，但分析表面
- **3分**: 关联网络，能分析复杂要素间的关系，形成关系网络
- **4分**: 结构建模，能构建系统结构模型，定量分析动态演化
- **5分**: 机制洞察，能揭示系统深层运行机制，具有预测性洞见

### Level-3: 序列层级 (1-5分)
- **1分**: 单步论证，论证过程简单，缺乏多角度推演
- **2分**: 线性推理，能进行基础多步推理，但链条单一脆弱
- **3分**: 多链推理，能构建多条证据链，论证相对严谨
- **4分**: 系统框架，能构建完整分析框架，逻辑严密，稳健性强
- **5分**: 范式级推演，推理过程开创性，影响深远意义重大

### Level-4: 概念层级 (1-5分)
- **1分**: 概念应用，能运用已有理论解释现象，无超出常规范畴贡献
- **2分**: 概念整合，有效整合多个概念，形成新分析视角
- **3分**: 理论拓展，能对现有理论局部修正，形成新价值观点
- **4分**: 理论重构，能批判性重构理论体系，提出具有相当解释力的新理论
- **5分**: 范式创新，能提出全新的、颠覆性的元理论，具有引领学科发展潜力

## 🗂️ 输出格式

### JSON报告结构

```json
{
  "evaluation_metadata": {
    "evaluation_time": "2025-11-19T14:26:07.641323",
    "evaluator_version": "1.0.0",
    "paper_path": "paper.pdf",
    "title": "论文标题",
    "field": "研究领域"
  },
  "level_1_score": 4,
  "level_2_score": 3,
  "level_3_score": 4,
  "level_4_score": 2,
  "overall_score": 3.3,
  "research_type": "系统深化型 - 研究均衡扎实，在多个认知层级都有较好表现",
  "strengths": [
    "能够全面系统地梳理学科基础概念，具有扎实的学术素养",
    "构建了完整严谨的推理框架，具有良好的逻辑架构"
  ],
  "improvement_suggestions": [
    "突出理论创新：建议寻求超越现有理论范式的突破性思考"
  ]
}
```

## 📈 可视化示例

评估完成后，您将看到类似这样的终端输出：

```
================================================================================
  📊 研究深度评估结果 / Research Depth Evaluation Results
================================================================================

📄 论文标题: 铝电解生产智能优化制造研究综述
📂 文件路径: paper.pdf
⏰ 评估时间: 2025-11-19T14:26:07.641323

🎯 各层级得分 (1-5分):
🟢 Level-1: 属性层级 (基本认知) - 得分: 4/5分
分析: 论文系统梳理了铝电解生产领域的核心概念...
评分标准: 系统整合，能系统化梳理概念体系，形成完整知识框架

🟡 Level-2: 空间层级 (结构分析) - 得分: 3/5分
...

🏆 综合得分: 3.3/5.0 - 🟢 Excellent
📊 研究类型: 系统深化型 - 研究均衡扎实，在多个认知层级都有较好表现

💪 研究优势:
  ✓ 能够全面系统地梳理学科基础概念，具有扎实的学术素养
  ✓ 构建了完整严谨的推理框架，具有良好的逻辑架构

🎯 改进建议:
  ⚡ 突出理论创新：建议寻求超越现有理论范式的突破性思考
```

## 🔧 高级配置

### 自定义评估权重

如果需要自定义各层级的评估权重，可以修改评估器的计算方法：

```python
# 在ResearchDepthEvaluator类中修改
def calculate_overall_score(self, scores):
    # 自定义权重：Level 1-4权重分别为 0.2, 0.3, 0.3, 0.2
    weights = [0.2, 0.3, 0.3, 0.2]
    return sum(score * weight for score, weight in zip(scores, weights))
```

### 批量评估

建议使用脚本进行批量评估：

```bash
#!/bin/bash
# batch_evaluate.sh
for file in papers/*.pdf; do
    echo "评估文件: $file"
    python research_depth_evaluator.py "$file" --output-dir "batch_results"
    sleep 5  # 避免API限制
done
```

## ⚠️ 注意事项

1. **API使用限制**: 请遵守Google Gemini API的使用条款和频率限制
2. **文件格式**: 建议使用PDF格式，可获得最佳的文本提取效果
3. **评估时间**: 完整评估可能需要1-3分钟，取决于文档长度
4. **准确性**: AI评估结果仅供参考，请结合人工判断使用

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进这个项目：

1. Fork本仓库
2. 创建特性分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'Add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 开启Pull Request

## 📄 许可证

本项目采用MIT许可证 - 查看[LICENSE](LICENSE)文件了解详情

## 📞 联系方式

如有问题或建议，请通过以下方式联系：
- 提交GitHub Issue
- 发送邮件至项目维护者

---

**⭐ 如果这个工具对你有帮助，请给项目一个Star！**
