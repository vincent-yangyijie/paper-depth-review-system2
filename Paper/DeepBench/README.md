# DeepBench评估系统

基于RACE和FACT框架的学术内容评估平台

## 📋 概述

DeepBench是一个先进的学术内容评估系统，专门为论文和研究报告的质量评估而设计。该系统实现了两种互补的评估框架：

### RACE评估框架（报告质量评估）
- **📚 全面性 (Comprehensiveness)**：评估研究主题的覆盖广度和深度
- **🔍 洞察力/深度 (Insight/Depth)**：评估分析和洞察生成质量
- **📋 指令遵循 (Instruction Following)**：检查对特定任务要求的遵循程度
- **📖 可读性 (Readability)**：评估清晰度、组织性和呈现质量

### FACT评估框架（事实与引用评估）
- **声明-URL提取**：自动提取事实声明及其引用来源
- **去重处理**：移除冗余声明-URL对
- **支持验证**：使用网络爬取和LLM判断验证引用支持
- **引用指标计算**：计算引用准确率和有效引用数

## 🚀 快速开始

### 环境要求

- Python 3.8+
- Google Gemini API密钥

### 安装依赖

```bash
cd DeepBench
pip install -r requirements.txt
```

### 设置API密钥

```bash
# 设置Google API密钥
export GOOGLE_API_KEY="your-google-api-key-here"

# 或者设置Gemini专用密钥
export GEMINI_API_KEY="your-gemini-api-key-here"
```

### 运行系统

```bash
# 启动评估服务
python main.py
```

服务将在 `http://localhost:8001` 启动，提供RESTful API接口。

### 运行测试

```bash
# 运行评估系统测试
python test_evaluation.py
```

## 📚 API使用指南

### 基本用法

#### RACE评估

```python
import requests

# 评估学术论文的质量
response = requests.post("http://localhost:8001/evaluate/race", json={
    "content": "您的论文内容...",
    "content_type": "paper",
    "task_requirements": [
        "分析核心问题",
        "提供实验证据",
        "讨论研究意义"
    ]
})

evaluation_id = response.json()["evaluation_id"]

# 获取评估结果
result = requests.get(f"http://localhost:8001/evaluation/{evaluation_id}")
print(result.json())
```

#### FACT评估

```python
# 评估事实引用质量
response = requests.post("http://localhost:8001/evaluate/fact", json={
    "content": "您的研究内容...",
    "reference_urls": [
        "https://example.com/paper1",
        "https://example.com/paper2"
    ]
})

evaluation_id = response.json()["evaluation_id"]
result = requests.get(f"http://localhost:8001/evaluation/{evaluation_id}")
```

#### 组合评估

```python
# 同时运行RACE和FACT评估
response = requests.post("http://localhost:8001/evaluate/combined", json={
    "content": "您的完整研究内容...",
    "content_type": "paper",
    "task_requirements": ["要求1", "要求2"],
    "reference_urls": ["url1", "url2"]
})
```

### API端点

| 端点 | 方法 | 描述 |
|------|------|------|
| `/evaluate/race` | POST | 执行RACE评估 |
| `/evaluate/fact` | POST | 执行FACT评估 |
| `/evaluate/combined` | POST | 执行组合评估 |
| `/evaluation/{id}` | GET | 获取评估结果 |
| `/session/{id}` | GET | 获取会话评估历史 |
| `/health` | GET | 健康检查 |

### 请求参数

#### EvaluationRequest
```json
{
    "content": "待评估的学术内容文本",
    "content_type": "paper|report|analysis",
    "evaluation_type": "race|fact|combined",
    "task_requirements": ["具体任务要求列表"],
    "reference_urls": ["参考URL列表"],
    "metadata": {"额外元数据": "值"}
}
```

## 📊 评估结果说明

### RACE评估结果

```json
{
    "overall_score": 8.5,
    "weighted_breakdown": {
        "comprehensiveness": 0.25,
        "insight_depth": 0.30,
        "instruction_following": 0.25,
        "readability": 0.20
    },
    "comprehensiveness": {
        "overall_score": 8.2,
        "breadth_score": 8.5,
        "depth_score": 7.8,
        "coverage_topics": ["主题1", "主题2"],
        "missing_topics": ["缺失主题"],
        "reasoning": "详细评估理由"
    },
    "insight_depth": {
        "overall_score": 8.8,
        "analysis_quality": 8.5,
        "insight_generation": 9.0,
        "critical_thinking": 8.9,
        "key_insights": ["关键洞察1", "关键洞察2"],
        "reasoning": "评估理由"
    },
    "instruction_following": {
        "overall_score": 8.0,
        "followed_requirements": ["遵循的要求"],
        "missed_requirements": ["遗漏的要求"],
        "reasoning": "遵循情况分析"
    },
    "readability": {
        "overall_score": 8.5,
        "strengths": ["优点1", "优点2"],
        "improvements": ["改进建议"],
        "reasoning": "可读性分析"
    },
    "summary": "总体评价摘要"
}
```

### FACT评估结果

```json
{
    "overall_score": 7.8,
    "statement_extraction": {
        "total_extracted": 15,
        "extraction_method": "llm_based",
        "average_confidence": 0.85
    },
    "deduplication": {
        "original_pairs": 15,
        "unique_pairs": 12,
        "duplicates_removed": 3,
        "deduplication_method": "combined"
    },
    "citation_metrics": {
        "total_statements": 12,
        "verified_statements": 12,
        "citation_accuracy": 0.83,
        "valid_citations": 10,
        "invalid_citations": 2,
        "average_support_strength": 0.75,
        "coverage_score": 0.78
    },
    "summary": "FACT评估总体摘要"
}
```

## 🔧 系统架构

```
DeepBench/
├── main.py                 # FastAPI主服务
├── models/
│   └── evaluation.py       # 数据模型定义
├── evaluators/
│   ├── race_evaluators.py  # RACE评估框架
│   └── fact_evaluators.py  # FACT评估框架
├── test_evaluation.py      # 系统测试
├── requirements.txt        # 依赖配置
└── README.md              # 文档
```

### 核心组件

- **评估调度器**: 基于FastAPI的异步任务调度
- **RACE评估器**: 四个维度的并行质量评估
- **FACT评估器**: 四阶段的事实引用验证
- **状态管理**: 会话和评估任务的状态跟踪

## 🎯 评估维度详解

### RACE框架评估标准

#### 全面性评估
- **覆盖广度**: 相关领域、背景知识、多学科视角
- **覆盖深度**: 核心问题分析、理论支撑、实证证据
- **主题识别**: 覆盖主题 vs 缺失主题分析

#### 洞察力/深度评估
- **分析质量**: 方法适当性、理论框架、数据解释
- **洞察生成**: 新见解发现、模式识别、预测建议
- **批判性思维**: 假设质疑、替代解释、局限性识别

#### 指令遵循评估
- **要求遵循**: 任务要求完整履行、规范遵守
- **完成度**: 核心任务达成、质量标准符合
- **规范符合**: 学术标准、格式要求、引用正确性

#### 可读性评估
- **清晰度**: 语言简洁、概念明确、论证连贯
- **组织性**: 结构合理、过渡流畅、信息层次
- **呈现质量**: 格式专业、视觉效果、整体美观

### FACT框架评估标准

#### 声明提取
- **事实识别**: 区分事实陈述、观点、推测
- **引用关联**: 为声明找到最相关来源URL
- **置信度评估**: 提取准确性量化评估

#### 去重处理
- **精确匹配**: 完全相同声明的识别和合并
- **语义去重**: 相似声明的智能识别和合并
- **组合策略**: 多层次去重确保唯一性

#### 支持验证
- **网页验证**: 网络爬取和内容匹配验证
- **LLM验证**: 智能判断声明与来源的相关性
- **证据评估**: 支持强度和证据质量评估

#### 引用指标
- **准确率计算**: 得到有效支持的声明比例
- **覆盖度评估**: 引用支持的全面性和深度
- **质量度量**: 平均支持强度和验证置信度

## 🚀 部署和扩展

### Docker部署

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8001

CMD ["python", "main.py"]
```

### 扩展开发

系统设计支持轻松扩展：

1. **添加新的评估维度**: 在`race_evaluators.py`中实现新的评估器
2. **自定义评估逻辑**: 修改权重配置和评分算法
3. **集成外部验证**: 扩展`WebVerifier`和`LLMVerifier`
4. **添加新的内容类型**: 扩展`content_type`支持

## 📈 性能优化

- **异步处理**: 所有评估任务异步执行，不阻塞API响应
- **并行评估**: RACE和FACT评估可并行运行
- **结果缓存**: 避免重复评估相同内容
- **资源限制**: 自动限制并发评估任务数量

## 🤝 贡献指南

1. Fork项目仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建Pull Request

## 📄 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- 基于Google Gemini的强大AI能力
- CrewAI框架提供的多代理协作支持
- FastAPI的高性能异步Web框架

---

**DeepBench** - 让学术评估更智能、更全面、更可靠！
