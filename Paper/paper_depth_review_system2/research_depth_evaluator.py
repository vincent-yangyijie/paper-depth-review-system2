#!/usr/bin/env python3
"""
Research Depth Level Assessment Tool
基于DRE-Bench认知层级框架的论文研究深度评估工具

评估论文在四个认知层级的深度：
- Level-1: 属性层级 (基本认知)
- Level-2: 空间层级 (结构分析)
- Level-3: 序列层级 (系统推演)
- Level-4: 概念层级 (范式创新)
"""

import asyncio
import os
import sys
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union
import google.generativeai as genai

try:
    import PyPDF2
    HAS_PYPDF2 = True
except ImportError:
    HAS_PYPDF2 = False

# 添加项目路径
sys.path.append('agent_paper')
sys.path.append('DeepBench')

# 尝试导入现有模块
try:
    from utils.document_processor import DocumentProcessor
except ImportError:
    print("⚠️  DocumentProcessor 不可用，将使用简化版本")
    DocumentProcessor = None

try:
    from DeepBench.html_report_generator import HTMLReportGenerator
    print("✅ 已加载现有评估模块")
except ImportError:
    print("⚠️  HTMLReportGenerator 不可用，将使用简化版本")
    HTMLReportGenerator = None


class Colors:
    """终端颜色输出"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'


class DepthEvaluationResult:
    """深度评估结果类"""

    def __init__(self):
        self.level_1_score = 0  # 属性层级 (1-5分)
        self.level_2_score = 0  # 空间层级 (1-5分)
        self.level_3_score = 0  # 序列层级 (1-5分)
        self.level_4_score = 0  # 概念层级 (1-5分)

        self.level_1_analysis = ""  # Level-1详细分析
        self.level_2_analysis = ""  # Level-2详细分析
        self.level_3_analysis = ""  # Level-3详细分析
        self.level_4_analysis = ""  # Level-4详细分析

        self.overall_score = 0.0  # 加权综合得分
        self.research_type = ""  # 研究类型分析
        self.strengths = []  # 优势
        self.improvement_suggestions = []  # 改进建议
        self.evaluation_metadata = {}


class ResearchDepthEvaluator:
    """论文研究深度评估器"""

    def __init__(self, api_key: Optional[str] = None):
        """初始化评估器"""
        self.api_key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

        if not self.api_key:
            raise ValueError("需要设置GEMINI_API_KEY或GOOGLE_API_KEY环境变量")

        # 初始化Gemini API
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')

        # 初始化文档处理器
        self.document_processor = DocumentProcessor() if DocumentProcessor else None

    def print_header(self, title: str):
        """打印评估标题"""
        print(f"\n{Colors.BOLD}{'='*70}")
        print(f"  {title}")
        print(f"{'='*70}{Colors.END}")

    def print_level_analysis(self, level: int, score: int, analysis: str):
        """打印层级分析结果"""
        level_names = {
            1: "属性层级 (基本认知)",
            2: "空间层级 (结构分析)",
            3: "序列层级 (系统推演)",
            4: "概念层级 (范式创新)"
        }

        colors = [Colors.RED, Colors.YELLOW, Colors.BLUE, Colors.GREEN]

        print(f"\n{colors[level-1]}📊 Level-{level}: {level_names[level]} - 得分: {score}/5分{Colors.END}")
        print(f"分析: {analysis}")

        # 显示评分说明
        score_descriptions = self.get_score_descriptions(level)
        if score_descriptions and score in score_descriptions:
            print(f"评分标准: {score_descriptions[score]}")

    def get_score_descriptions(self, level: int) -> Dict[int, str]:
        """获取各层级评分标准描述"""
        descriptions = {
            1: {  # Level-1: 属性层级
                1: "初步识别: 能提及相关概念但定义模糊，缺乏系统性梳理",
                2: "基础描述: 能正确界定核心概念，但分析较为表面",
                3: "清晰分类: 能准确定义和区分关键概念，文献基础牢固",
                4: "系统整合: 能系统化梳理概念体系，形成完整的知识框架",
                5: "批判性界定: 对关键概念提出创新性界定，具有颠覆性认知贡献"
            },
            2: {  # Level-2: 空间层级
                1: "要素罗列: 仅能识别系统组成成分，未阐明内在关联",
                2: "简单关联: 能识别基础的要素关系，但分析较为表面",
                3: "关联网络: 能分析复杂要素间关系，形成关系网络",
                4: "结构建模: 构建系统结构模型，能定量分析动态演化",
                5: "机制洞察: 揭示系统的深层运行机制，具有预测性洞见"
            },
            3: {  # Level-3: 序列层级
                1: "单步论证: 论证过程简单，缺乏多角度推演",
                2: "线性推理: 能进行基础多步推理，但链条脆弱",
                3: "多链推理: 构建多条证据链，支持较强",
                4: "系统框架: 构建完整分析框架，逻辑严密，稳健性强",
                5: "范式级推演: 论证过程具有开创性，影响深远"
            },
            4: {  # Level-4: 概念层级
                1: "概念应用: 能运用已有理论解释现象，无超出常规范畴贡献",
                2: "概念整合: 有效整合多个概念，形成新视域",
                3: "理论拓展: 对现有理论局部修正，形成新观点",
                4: "理论重构: 批判性重构理论体系，提出系统新理论",
                5: "范式创新: 提出颠覆性元理论，具有引领学科发展潜力"
            }
        }
        return descriptions.get(level, {})

    async def evaluate_level(self, level: int, paper_content: str, metadata: Dict) -> Tuple[int, str]:
        """
        评估特定层级的研究深度

        Args:
            level: 评估层级 (1-4)
            paper_content: 论文文本内容
            metadata: 论文元数据

        Returns:
            Tuple[int, str]: (分数, 详细分析)
        """

        # 构建评估prompt
        prompts = {
            1: """
请评估本文在"属性层级"（基本认知层级）的表现，考察论文对学科基本概念、术语和现象的认识程度。

请从以下维度进行综合评判：
1. 核心概念的准确定义和界定
2. 学科术语的使用规范性
3. 对领域内经典概念的掌握程度
4. 研究问题的边界清晰度

基于以上分析，给出1-5分的评分并详细说明理由。

评分标准：
1分：初步识别，能提及相关概念但定义模糊，不成系统
2分：基础描述，能正确描述核心概念，但缺乏深度分析
3分：清晰分类，能准确定义和区分关键概念，文献基础牢固
4分：系统整合，能系统化梳理概念体系，形成完整知识框架
5分：批判性界定，对关键概念提出创新性界定，具有颠覆性认知贡献

论文内容：
{content}

请给出详细分析和评分理由。
""",
            2: """
请评估本文在"空间层级"（结构分析层级）的表现，考察论文对研究系统中各要素的相互关系和动态变化的分析能力。

请从以下维度进行综合评判：
1. 系统要素关联的识别和分析
2. 变量/组件间的相互作用分析
3. 系统动态过程的描述和模型构建
4. 结构复杂程度的分析深度
5. 多变量关系的定量/定性分析

基于以上分析，给出1-5分的评分并详细说明理由。

评分标准：
1分：要素罗列，仅能识别系统组成，未阐明内在关联
2分：简单关联，能识别基础的要素关系，但分析表面
3分：关联网络，能分析复杂要素间关系，形成关系网络
4.结构建模，能构建系统结构模型，定量分析动态演化
5分：机制洞察，能揭示系统深层运行机制，具有预测性洞见

论文内容：
{content}

请给出详细分析和评分理由。
""",
            3: """
请评估本文在"序列层级"（系统推演层级）的表现，考察论文进行多步骤逻辑推理和构建复杂分析框架的能力。

请从以下维度进行综合评判：
1. 推理过程的逻辑链条完整性
2. 从初始条件到结论的推理步骤数
3. 推理的稳健性和抗干扰能力
4. 方法、模型或理论框架的系统性
5. 复杂问题解决的效率和优化程度

基于以上分析，给出1-5分的评分并详细说明理由。

评分标准：
1分：单步论证，论证过程简单，缺乏多角度推演
2分：线性推理，能进行基础多步推理，但链条单一脆弱
3分：多链推理，能构建多条证据链，论证相对严谨
4分：系统框架，能构建完整分析框架，逻辑严密，稳健性强
5分：范式级推演，推理过程开创性，影响深远意义重大

论文内容：
{content}

请给出详细分析和评分理由。
""",
            4: """
请评估本文在"概念层级"（范式创新层级）的表现，考察论文整合高阶抽象概念和实现理论突破的能力。

请从以下维度进行综合评判：
1. 是否提炼出超越具体情境的元概念或普适原理
2. 对既有理论范式的修正、拓展或重构程度
3. 新概念、理论或理论框架的迁移性和解释范围
4. 研究成果对学科发展方向的启发价值
5. 是否具有开创性，颠覆传统认知

基于以上分析，给出1-5分的评分并详细说明理由。

评分标准：
1分：概念应用，能运用已有理论解释现象，无超出常规范畴贡献
2分：概念整合，有效整合多个概念，形成新分析视角
3分：理论拓展，能对现有理论局部修正，形成新价值观点
4分：理论重构，能批判性重构理论体系，提出具有相当解释力的新理论
5分：范式创新，能提出全新的、颠覆性的元理论，具有引领学科发展潜力

论文内容：
{content}

请给出详细分析和评分理由。
"""

        }

        prompt = prompts[level].format(content=paper_content[:8000])  # 限制token

        try:
            response = await self.model.generate_content_async(prompt)

            if response and response.text:
                analysis = response.text.strip()

                # 从分析中提取分数 (尝试多种格式)
                import re
                score_patterns = [
                    r'得分[：:]?\s*(\d+)',
                    r'评分[：:]?\s*(\d+)',
                    r'分数[：:]?\s*(\d+)',
                    r'(\d+)/5',
                    r'Level-\d+[：:]?\s*(\d+)',
                ]

                score = 1  # 默认分数
                for pattern in score_patterns:
                    match = re.search(pattern, analysis, re.IGNORECASE)
                    if match:
                        extracted_score = int(match.group(1))
                        if 1 <= extracted_score <= 5:
                            score = extracted_score
                            break

                return score, analysis
            else:
                return 1, "AI评估失败，返回默认分数"

        except Exception as e:
            print(f"⚠️  Level-{level}评估失败: {e}")
            return 1, f"评估过程中发生错误: {str(e)}"

    async def evaluate_paper_depth(self, paper_path: str, metadata: Optional[Dict] = None) -> DepthEvaluationResult:
        """
        执行完整的论文深度评估

        Args:
            paper_path: 论文文件路径 (支持PDF/TXT/MD)
            metadata: 论文元数据 (标题、作者、领域等)

        Returns:
            DepthEvaluationResult: 完整的评估结果
        """

        result = DepthEvaluationResult()

        # 设置元数据
        if metadata:
            result.evaluation_metadata.update(metadata)
        result.evaluation_metadata.update({
            'evaluation_time': datetime.now().isoformat(),
            'evaluator_version': '1.0.0',
            'paper_path': paper_path
        })

        print(f"\n🔍 开始评估论文: {Path(paper_path).name}")

        # 1. 提取文本内容
        print("\n📄 步骤1: 提取论文内容")
        try:
            if paper_path.endswith('.pdf'):
                # 尝试使用现有的DocumentProcessor
                if DocumentProcessor:
                    try:
                        with open(paper_path, 'rb') as f:
                            content = f.read()
                        paper_text = self.document_processor.process_file(content, paper_path)
                    except Exception as e:
                        print(f"⚠️  DocumentProcessor失败，尝试备用方法: {e}")
                        raise e
                else:
                    raise ImportError("DocumentProcessor不可用")

            else:
                # 直接读取文本文件
                with open(paper_path, 'r', encoding='utf-8') as f:
                    paper_text = f.read()

            print(f"✅ 文本提取成功: {len(paper_text)} 字符")

        except (UnicodeDecodeError, ImportError, Exception) as e:
            print(f"❌ 主处理器失败: {e}")

            # 尝试PyPDF2备用处理器
            if paper_path.endswith('.pdf') and HAS_PYPDF2:
                try:
                    print("🔄 尝试PyPDF2备用处理器...")
                    with open(paper_path, 'rb') as file:
                        pdf_reader = PyPDF2.PdfReader(file)
                        paper_text = ""
                        for page in pdf_reader.pages:
                            text = page.extract_text()
                            paper_text += text + "\n"

                    print(f"✅ PyPDF2备用处理成功: {len(paper_text)} 字符")
                except Exception as e2:
                    print(f"❌ 所有PDF处理方法都失败: {e2}")
                    return result
            else:
                print("❌ 无法处理PDF文件，没有可用的处理器")
                return result

        # 2. 分层评估
        print("\n📊 步骤2: 执行4层级深度评估")

        # 评估Level-1
        print("评估 Level-1 (属性层级)...")
        result.level_1_score, result.level_1_analysis = await self.evaluate_level(1, paper_text, result.evaluation_metadata)

        # 评估Level-2
        print("评估 Level-2 (空间层级)...")
        result.level_2_score, result.level_2_analysis = await self.evaluate_level(2, paper_text, result.evaluation_metadata)

        # 评估Level-3
        print("评估 Level-3 (序列层级)...")
        result.level_3_score, result.level_3_analysis = await self.evaluate_level(3, paper_text, result.evaluation_metadata)

        # 评估Level-4
        print("评估 Level-4 (概念层级)...")
        result.level_4_score, result.level_4_analysis = await self.evaluate_level(4, paper_text, result.evaluation_metadata)

        # 3. 计算综合得分
        print("\n📈 步骤3: 计算综合评估结果")

        # 加权平均 (各层级权重相同)
        scores = [result.level_1_score, result.level_2_score, result.level_3_score, result.level_4_score]
        result.overall_score = sum(scores) / len(scores)

        # 确定研究类型
        result.research_type = self.determine_research_type(scores)

        # 生成优势分析
        result.strengths = self.analyze_strengths(scores)

        # 生成改进建议
        result.improvement_suggestions = self.generate_improvements(scores)

        # 4. 输出结果
        result.evaluation_metadata['completion_time'] = datetime.now().isoformat()

        return result

    def determine_research_type(self, scores: List[int]) -> str:
        """根据得分确定研究类型"""
        levels = [1, 2, 3, 4]  # 对应score indices

        max_level = scores.index(max(scores)) + 1
        balanced = all(score >= 3 for score in scores)

        if balanced and max(scores) >= 4:
            return "系统深化型 - 研究均衡扎实，在多个认知层级都有较好表现"
        elif max_level == 4:
            return "创新突破型 - 理论贡献突出，具有范式级创新潜力"
        elif max_level <= 2:
            return "基础扎实型 - 在基本认知和结构分析层面表现出色"
        else:
            return "综合型研究 - 具备一定理论深度和技术创新价值"

    def analyze_strengths(self, scores: List[int]) -> List[str]:
        """分析研究的优势"""
        strengths = []

        if scores[0] >= 4:  # Level-1 Excellent
            strengths.append("能够全面系统地梳理学科基础概念，具有扎实的学术素养")
        if scores[1] >= 4:  # Level-2 Excellent
            strengths.append("对系统复杂关系的分析深入，能够揭示要素间的深层关联")
        if scores[2] >= 4:  # Level-3 Excellent
            strengths.append("构建了完整严谨的推理框架，具有良好的逻辑架构")
        if scores[3] >= 4:  # Level-4 Excellent
            strengths.append("展现出前瞻性的理论创新，具有引领学科发展的潜力")

        if not strengths:
            strengths.append("研究具有良好的基础，具有进一步发展的潜力")

        return strengths

    def generate_improvements(self, scores: List[int]) -> List[str]:
        """生成改进建议"""
        suggestions = []

        if scores[0] <= 2:
            suggestions.append("提升基础认知层级：建议加强核心概念的系统梳理和批判性分析")
        if scores[1] <= 2:
            suggestions.append("加强结构分析：建议深入分析系统中各要素的复杂关系和动态变化")
        if scores[2] <= 2:
            suggestions.append("完善逻辑推演：建议构建更完整的推理链条和论证框架")
        if scores[3] <= 2:
            suggestions.append("突出理论创新：建议寻求超越现有理论范式的突破性思考")

        if all(score >= 3 for score in scores):
            suggestions.append("建议向更高层级跃进，在现有基础上寻求理论创新突破")

        return suggestions or ["整体表现良好，可考虑向理论创新层级拓展"]

    def print_evaluation_results(self, result: DepthEvaluationResult):
        """打印评估结果到终端"""
        self.print_header("📊 研究深度评估结果 / Research Depth Evaluation Results")

        # 论文信息
        if result.evaluation_metadata.get('title'):
            print(f"\n📄 论文标题: {result.evaluation_metadata['title']}")
        print(f"📂 文件路径: {result.evaluation_metadata.get('paper_path', 'Unknown')}")
        print(f"⏰ 评估时间: {result.evaluation_metadata.get('completion_time', datetime.now().isoformat())}")

        # 各层级得分
        print(f"\n🎯 各层级得分 (1-5分):")
        self.print_level_analysis(1, result.level_1_score, result.level_1_analysis[:200] + "..." if len(result.level_1_analysis) > 200 else result.level_1_analysis)
        self.print_level_analysis(2, result.level_2_score, result.level_2_analysis[:200] + "..." if len(result.level_2_analysis) > 200 else result.level_2_analysis)
        self.print_level_analysis(3, result.level_3_score, result.level_3_analysis[:200] + "..." if len(result.level_3_analysis) > 200 else result.level_3_analysis)
        self.print_level_analysis(4, result.level_4_score, result.level_4_analysis[:200] + "..." if len(result.level_4_analysis) > 200 else result.level_4_analysis)

        # 综合评价
        overall_grade = "🟢 Excellent" if result.overall_score >= 4.0 else "🟡 Good" if result.overall_score >= 3.0 else "🟠 Satisfactory" if result.overall_score >= 2.0 else "🔴 Needs Improvement"

        print(f"\n🏆 综合得分: {result.overall_score:.1f}/5.0 - {overall_grade}")
        print(f"📊 研究类型: {result.research_type}")

        # 优势
        if result.strengths:
            print(f"\n💪 研究优势:")
            for strength in result.strengths:
                print(f"  ✓ {strength}")

        # 改进建议
        if result.improvement_suggestions:
            print(f"\n🎯 改进建议:")
            for suggestion in result.improvement_suggestions:
                print(f"  ⚡ {suggestion}")

        self.print_header("评估完成 / Evaluation Complete")

    async def evaluate_and_generate_report(self, paper_path: str, metadata: Optional[Dict] = None, output_dir: str = "results") -> Optional[str]:
        """
        执行完整评估并生成HTML报告

        Args:
            paper_path: 论文路径
            metadata: 元数据
            output_dir: 输出目录

        Returns:
            Optional[str]: 生成的HTML报告路径
        """

        # 执行评估
        result = await self.evaluate_paper_depth(paper_path, metadata)

        # 打印终端结果
        self.print_evaluation_results(result)

        # 生成JSON结果
        json_result = {
            'evaluation_metadata': result.evaluation_metadata,
            'level_1_score': result.level_1_score,
            'level_2_score': result.level_2_score,
            'level_3_score': result.level_3_score,
            'level_4_score': result.level_4_score,
            'level_1_analysis': result.level_1_analysis,
            'level_2_analysis': result.level_2_analysis,
            'level_3_analysis': result.level_3_analysis,
            'level_4_analysis': result.level_4_analysis,
            'overall_score': result.overall_score,
            'research_type': result.research_type,
            'strengths': result.strengths,
            'improvement_suggestions': result.improvement_suggestions
        }

        # 保存JSON文件
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        paper_name = Path(paper_path).stem
        json_path = os.path.join(output_dir, f'research_depth_eval_{paper_name}_{timestamp}.json')

        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(json_result, f, indent=2, ensure_ascii=False)

        print(f"📄 JSON报告已保存: {json_path}")

        # TODO: 生成HTML报告 (需要实现HTML模板)
        html_path = None
        if HTMLReportGenerator:
            html_path = await self.generate_html_report(result, paper_path, output_dir)
            print(f"🌐 HTML报告已生成: {html_path}")

        return json_path

    async def generate_html_report(self, result: DepthEvaluationResult, paper_path: str, output_dir: str) -> Optional[str]:
        """
        生成HTML报告 (待实现)
        """
        # TODO: 实现HTML报告生成，包含雷达图可视化
        print("⚠️  HTML报告生成暂未实现")
        return None


async def main():
    """主函数 - 命令行工具"""

    import argparse

    parser = argparse.ArgumentParser(description='论文研究深度评估工具')
    parser.add_argument('paper_path', help='论文文件路径 (PDF/TXT/MD)')
    parser.add_argument('--title', help='论文标题')
    parser.add_argument('--author', help='作者')
    parser.add_argument('--field', help='研究领域')
    parser.add_argument('--output-dir', default='results', help='输出目录')
    parser.add_argument('--quiet', action='store_true', help='静默模式，不显示详细输出')

    args = parser.parse_args()

    # 检查API密钥
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print(f"{Colors.RED}❌ 错误: 未设置GEMINI_API_KEY或GOOGLE_API_KEY环境变量{Colors.END}")
        print("请设置环境变量后重新运行")
        return

    print(f"✅ API密钥状态: 已设置 ({api_key[:20]}...)")

    # 检查文件存在
    if not os.path.exists(args.paper_path):
        print(f"{Colors.RED}❌ 错误: 文件不存在 {args.paper_path}{Colors.END}")
        return

    # 构造元数据
    metadata = {}
    if args.title:
        metadata['title'] = args.title
    if args.author:
        metadata['author'] = args.author
    if args.field:
        metadata['field'] = args.field

    # 初始化评估器
    try:
        evaluator = ResearchDepthEvaluator(api_key=api_key)
    except ValueError as e:
        print(f"{Colors.RED}❌ 错误: {e}{Colors.END}")
        return

    # 执行评估
    try:
        await evaluator.evaluate_and_generate_report(
            args.paper_path,
            metadata=metadata,
            output_dir=args.output_dir
        )
    except KeyboardInterrupt:
        print(f"\n\n⚠️  评估被用户中断")
    except Exception as e:
        print(f"{Colors.RED}❌ 评估过程中发生错误: {e}{Colors.END}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
