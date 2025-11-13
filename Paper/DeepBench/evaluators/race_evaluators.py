"""
RACE评估框架实现
针对论文和研究报告的质量评估
"""

from typing import List, Dict, Any, Optional
import asyncio
import os
from crewai import Agent, Task, Crew

from models.evaluation import (
    ComprehensivenessScore, InsightDepthScore, InstructionFollowingScore,
    ReadabilityScore, RACEScore, EvaluationInput
)

class GeminiLLM:
    """占位类（保留历史结构，不再直接使用）"""
    def __init__(self, model_name: str = "gemini-2.0-flash"):
        self.model_name = model_name

class ComprehensivenessEvaluator:
    """全面性评估器"""

    def __init__(self, model_name: str = "gemini-2.0-flash"):
        """初始化评估器"""
        gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if gemini_key:
            os.environ["GEMINI_API_KEY"] = gemini_key

        self.llm = f"gemini/{model_name}"

        self.agent = Agent(
            role="学术论文全面性评估专家",
            goal="评估论文的主题覆盖广度和深度",
            backstory="""您是一位资深的学术编辑和同行评审专家，擅长评估学术论文的全面性。
            您注重研究主题的完整覆盖，既要考察广度（覆盖相关领域），也要考察深度（深入核心问题）。
            您会系统性地识别论文的优势和不足，为作者提供建设性的改进建议。""",
            llm=self.llm,
            verbose=True
        )

    async def evaluate(self, content: str, content_type: str = "paper") -> ComprehensivenessScore:
        """
        评估内容的全面性

        Args:
            content: 待评估内容
            content_type: 内容类型 (paper, report, etc.)

        Returns:
            全面性评分结果
        """
        evaluation_prompt = self._build_evaluation_prompt(content, content_type)

        task = Task(
            description=evaluation_prompt,
            agent=self.agent,
            expected_output="""请按以下JSON格式返回评估结果：
            {
                "breadth_score": 8.5,
                "depth_score": 7.2,
                "overall_score": 7.8,
                "coverage_topics": ["主题1", "主题2", "主题3"],
                "missing_topics": ["缺失主题1", "缺失主题2"],
                "reasoning": "详细的评估理由和解释"
            }"""
        )

        crew = Crew(agents=[self.agent], tasks=[task], verbose=True)

        try:
            result = await asyncio.get_event_loop().run_in_executor(None, crew.kickoff)
            return self._parse_result(str(result))
        except Exception as e:
            print(f"全面性评估失败: {str(e)}")
            return ComprehensivenessScore(
                breadth_score=5.0,
                depth_score=5.0,
                overall_score=5.0,
                coverage_topics=[],
                missing_topics=["评估失败"],
                reasoning=f"评估过程中出现错误: {str(e)}"
            )

    def _build_evaluation_prompt(self, content: str, content_type: str) -> str:
        """构建评估提示词"""
        truncated_content = content[:3000] + "..." if len(content) > 3000 else content

        content_type_map = {
            "paper": "学术论文",
            "report": "研究报告",
            "analysis": "分析报告"
        }
        type_name = content_type_map.get(content_type, "学术内容")

        prompt = f"""请评估以下{type_name}的全面性，从覆盖广度和深度两个维度进行分析：

评估内容：
{truncated_content}

请从以下方面进行评估：

1. 覆盖广度 (Breadth)：
   - 是否涵盖了相关领域的主要方面？
   - 是否包含了必要的背景知识和相关工作？
   - 是否考虑了多学科交叉的视角？

2. 覆盖深度 (Depth)：
   - 对核心问题的分析是否深入？
   - 是否提供了足够的理论支撑和实证证据？
   - 是否探讨了问题的复杂性和 nuance？

3. 识别覆盖的主题和缺失的主题

请提供具体的评分（0-10分）和详细的评估理由。"""

        return prompt

    def _parse_result(self, result: str) -> ComprehensivenessScore:
        """解析评估结果"""
        try:
            import json
            import re

            json_match = re.search(r'\{.*\}', result, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return ComprehensivenessScore(
                    breadth_score=float(data.get('breadth_score', 5.0)),
                    depth_score=float(data.get('depth_score', 5.0)),
                    overall_score=float(data.get('overall_score', 5.0)),
                    coverage_topics=data.get('coverage_topics', []),
                    missing_topics=data.get('missing_topics', []),
                    reasoning=data.get('reasoning', '')
                )
            else:
                return self._fallback_parse(result)
        except Exception as e:
            print(f"解析结果失败: {str(e)}")
            return self._fallback_parse(result)

    def _fallback_parse(self, result: str) -> ComprehensivenessScore:
        """备用解析方法"""
        return ComprehensivenessScore(
            breadth_score=5.0,
            depth_score=5.0,
            overall_score=5.0,
            coverage_topics=[],
            missing_topics=["解析失败"],
            reasoning=f"无法解析评估结果: {result[:200]}..."
        )

class InsightDepthEvaluator:
    """洞察力/深度评估器"""

    def __init__(self, model_name: str = "gemini-2.0-flash"):
        """初始化评估器"""
        gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if gemini_key:
            os.environ["GEMINI_API_KEY"] = gemini_key

        self.llm = f"gemini/{model_name}"

        self.agent = Agent(
            role="学术洞察力评估专家",
            goal="评估论文的分析质量和洞察生成能力",
            backstory="""您是一位学术研究方法论专家，专注于评估研究的洞察力和深度。
            您擅长识别创新性的分析框架、批判性思维的应用，以及对研究问题的独特见解。
            您会寻找超越表面现象的深度分析和原创性贡献。""",
            llm=self.llm,
            verbose=True
        )

    async def evaluate(self, content: str, content_type: str = "paper") -> InsightDepthScore:
        """
        评估内容的洞察力和深度

        Args:
            content: 待评估内容
            content_type: 内容类型

        Returns:
            洞察力深度评分结果
        """
        evaluation_prompt = self._build_evaluation_prompt(content, content_type)

        task = Task(
            description=evaluation_prompt,
            agent=self.agent,
            expected_output="""请按以下JSON格式返回评估结果：
            {
                "analysis_quality": 8.0,
                "insight_generation": 7.5,
                "critical_thinking": 8.2,
                "overall_score": 7.9,
                "key_insights": ["洞察点1", "洞察点2", "洞察点3"],
                "reasoning": "详细的评估理由和解释"
            }"""
        )

        crew = Crew(agents=[self.agent], tasks=[task], verbose=True)

        try:
            result = await asyncio.get_event_loop().run_in_executor(None, crew.kickoff)
            return self._parse_result(str(result))
        except Exception as e:
            print(f"洞察力评估失败: {str(e)}")
            return InsightDepthScore(
                analysis_quality=5.0,
                insight_generation=5.0,
                critical_thinking=5.0,
                overall_score=5.0,
                key_insights=[],
                reasoning=f"评估过程中出现错误: {str(e)}"
            )

    def _build_evaluation_prompt(self, content: str, content_type: str) -> str:
        """构建评估提示词"""
        truncated_content = content[:3000] + "..." if len(content) > 3000 else content

        prompt = f"""请评估以下内容的洞察力和分析深度：

评估内容：
{truncated_content}

请从以下方面进行评估：

1. 分析质量 (Analysis Quality)：
   - 分析方法是否适当和严谨？
   - 是否使用了合适的理论框架和分析工具？
   - 数据处理和解释是否准确？

2. 洞察生成 (Insight Generation)：
   - 是否产生了新的见解或发现？
   - 是否识别了重要的模式或趋势？
   - 是否提供了有价值的预测或建议？

3. 批判性思维 (Critical Thinking)：
   - 是否质疑了假设和前提？
   - 是否考虑了替代解释和观点？
   - 是否识别了研究的局限性？

请提取关键洞察点，并提供具体的评分和详细理由。"""

        return prompt

    def _parse_result(self, result: str) -> InsightDepthScore:
        """解析评估结果"""
        try:
            import json
            import re

            json_match = re.search(r'\{.*\}', result, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return InsightDepthScore(
                    analysis_quality=float(data.get('analysis_quality', 5.0)),
                    insight_generation=float(data.get('insight_generation', 5.0)),
                    critical_thinking=float(data.get('critical_thinking', 5.0)),
                    overall_score=float(data.get('overall_score', 5.0)),
                    key_insights=data.get('key_insights', []),
                    reasoning=data.get('reasoning', '')
                )
            else:
                return self._fallback_parse(result)
        except Exception as e:
            print(f"解析结果失败: {str(e)}")
            return self._fallback_parse(result)

    def _fallback_parse(self, result: str) -> InsightDepthScore:
        """备用解析方法"""
        return InsightDepthScore(
            analysis_quality=5.0,
            insight_generation=5.0,
            critical_thinking=5.0,
            overall_score=5.0,
            key_insights=[],
            reasoning=f"无法解析评估结果: {result[:200]}..."
        )

class InstructionFollowingEvaluator:
    """指令遵循评估器"""

    def __init__(self, model_name: str = "gemini-2.0-flash"):
        """初始化评估器"""
        gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if gemini_key:
            os.environ["GEMINI_API_KEY"] = gemini_key

        self.llm = f"gemini/{model_name}"

        self.agent = Agent(
            role="学术规范遵循评估专家",
            goal="评估内容对任务要求和学术规范的遵循程度",
            backstory="""您是一位学术写作导师和期刊编辑，专注于确保学术作品符合规范和要求。
            您擅长识别任务要求的完整履行、格式规范的遵守，以及学术标准的遵循。
            您会系统性地检查内容的完整性和规范性。""",
            llm=self.llm,
            verbose=True
        )

    async def evaluate(self, content: str, requirements: Optional[List[str]] = None,
                      content_type: str = "paper") -> InstructionFollowingScore:
        """
        评估内容的指令遵循程度

        Args:
            content: 待评估内容
            requirements: 任务要求列表
            content_type: 内容类型

        Returns:
            指令遵循评分结果
        """
        evaluation_prompt = self._build_evaluation_prompt(content, requirements, content_type)

        task = Task(
            description=evaluation_prompt,
            agent=self.agent,
            expected_output="""请按以下JSON格式返回评估结果：
            {
                "requirement_adherence": 8.5,
                "task_completion": 7.8,
                "specification_compliance": 8.2,
                "overall_score": 8.2,
                "followed_requirements": ["遵循的要求1", "遵循的要求2"],
                "missed_requirements": ["遗漏的要求1"],
                "reasoning": "详细的评估理由和解释"
            }"""
        )

        crew = Crew(agents=[self.agent], tasks=[task], verbose=True)

        try:
            result = await asyncio.get_event_loop().run_in_executor(None, crew.kickoff)
            return self._parse_result(str(result))
        except Exception as e:
            print(f"指令遵循评估失败: {str(e)}")
            return InstructionFollowingScore(
                requirement_adherence=5.0,
                task_completion=5.0,
                specification_compliance=5.0,
                overall_score=5.0,
                followed_requirements=[],
                missed_requirements=["评估失败"],
                reasoning=f"评估过程中出现错误: {str(e)}"
            )

    def _build_evaluation_prompt(self, content: str, requirements: Optional[List[str]],
                                content_type: str) -> str:
        """构建评估提示词"""
        truncated_content = content[:3000] + "..." if len(content) > 3000 else content

        requirements_text = ""
        if requirements:
            requirements_text = "\n具体要求：\n" + "\n".join(f"- {req}" for req in requirements)

        prompt = f"""请评估以下内容对任务要求和学术规范的遵循程度：

评估内容：
{truncated_content}

{requirements_text}

请从以下方面进行评估：

1. 要求遵循 (Requirement Adherence)：
   - 是否完全满足了指定的任务要求？
   - 是否涵盖了所有必要的组成部分？
   - 是否遵循了格式和结构规范？

2. 任务完成 (Task Completion)：
   - 核心任务是否得到充分完成？
   - 交付物是否符合预期质量标准？
   - 是否提供了完整和连贯的解决方案？

3. 规范符合 (Specification Compliance)：
   - 是否遵循了学术写作规范？
   - 引用和参考文献是否正确？
   - 格式和排版是否符合要求？

请识别遵循和遗漏的要求，并提供具体的评分和详细理由。"""

        return prompt

    def _parse_result(self, result: str) -> InstructionFollowingScore:
        """解析评估结果"""
        try:
            import json
            import re

            json_match = re.search(r'\{.*\}', result, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return InstructionFollowingScore(
                    requirement_adherence=float(data.get('requirement_adherence', 5.0)),
                    task_completion=float(data.get('task_completion', 5.0)),
                    specification_compliance=float(data.get('specification_compliance', 5.0)),
                    overall_score=float(data.get('overall_score', 5.0)),
                    followed_requirements=data.get('followed_requirements', []),
                    missed_requirements=data.get('missed_requirements', []),
                    reasoning=data.get('reasoning', '')
                )
            else:
                return self._fallback_parse(result)
        except Exception as e:
            print(f"解析结果失败: {str(e)}")
            return self._fallback_parse(result)

    def _fallback_parse(self, result: str) -> InstructionFollowingScore:
        """备用解析方法"""
        return InstructionFollowingScore(
            requirement_adherence=5.0,
            task_completion=5.0,
            specification_compliance=5.0,
            overall_score=5.0,
            followed_requirements=[],
            missed_requirements=["解析失败"],
            reasoning=f"无法解析评估结果: {result[:200]}..."
        )

class ReadabilityEvaluator:
    """可读性评估器"""

    def __init__(self, model_name: str = "gemini-2.0-flash"):
        """初始化评估器"""
        gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if gemini_key:
            os.environ["GEMINI_API_KEY"] = gemini_key

        self.llm = f"gemini/{model_name}"

        self.agent = Agent(
            role="学术写作可读性评估专家",
            goal="评估学术内容的清晰度、组织性和呈现质量",
            backstory="""您是一位学术写作教练和出版专家，专注于提升学术作品的可读性。
            您擅长评估内容的逻辑结构、语言清晰度和视觉呈现。
            您会提供具体的改进建议，帮助作者更好地传达研究发现。""",
            llm=self.llm,
            verbose=True
        )

    async def evaluate(self, content: str, content_type: str = "paper") -> ReadabilityScore:
        """
        评估内容的可读性

        Args:
            content: 待评估内容
            content_type: 内容类型

        Returns:
            可读性评分结果
        """
        evaluation_prompt = self._build_evaluation_prompt(content, content_type)

        task = Task(
            description=evaluation_prompt,
            agent=self.agent,
            expected_output="""请按以下JSON格式返回评估结果：
            {
                "clarity_score": 8.0,
                "organization_score": 7.5,
                "presentation_score": 8.2,
                "overall_score": 7.9,
                "strengths": ["优点1", "优点2"],
                "improvements": ["改进建议1", "改进建议2"],
                "reasoning": "详细的评估理由和解释"
            }"""
        )

        crew = Crew(agents=[self.agent], tasks=[task], verbose=True)

        try:
            result = await asyncio.get_event_loop().run_in_executor(None, crew.kickoff)
            return self._parse_result(str(result))
        except Exception as e:
            print(f"可读性评估失败: {str(e)}")
            return ReadabilityScore(
                clarity_score=5.0,
                organization_score=5.0,
                presentation_score=5.0,
                overall_score=5.0,
                strengths=[],
                improvements=["评估失败"],
                reasoning=f"评估过程中出现错误: {str(e)}"
            )

    def _build_evaluation_prompt(self, content: str, content_type: str) -> str:
        """构建评估提示词"""
        truncated_content = content[:3000] + "..." if len(content) > 3000 else content

        prompt = f"""请评估以下学术内容的清晰度、组织性和呈现质量：

评估内容：
{truncated_content}

请从以下方面进行评估：

1. 清晰度 (Clarity)：
   - 语言是否清晰易懂？
   - 概念是否得到充分解释？
   - 论证是否逻辑连贯？

2. 组织性 (Organization)：
   - 结构是否合理和清晰？
   - 章节过渡是否流畅？
   - 信息层次是否分明？

3. 呈现质量 (Presentation)：
   - 格式和排版是否专业？
   - 图表和视觉元素是否有效？
   - 整体美观性和可读性如何？

请识别优点和改进空间，并提供具体的评分和详细理由。"""

        return prompt

    def _parse_result(self, result: str) -> ReadabilityScore:
        """解析评估结果"""
        try:
            import json
            import re

            json_match = re.search(r'\{.*\}', result, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return ReadabilityScore(
                    clarity_score=float(data.get('clarity_score', 5.0)),
                    organization_score=float(data.get('organization_score', 5.0)),
                    presentation_score=float(data.get('presentation_score', 5.0)),
                    overall_score=float(data.get('overall_score', 5.0)),
                    strengths=data.get('strengths', []),
                    improvements=data.get('improvements', []),
                    reasoning=data.get('reasoning', '')
                )
            else:
                return self._fallback_parse(result)
        except Exception as e:
            print(f"解析结果失败: {str(e)}")
            return self._fallback_parse(result)

    def _fallback_parse(self, result: str) -> ReadabilityScore:
        """备用解析方法"""
        return ReadabilityScore(
            clarity_score=5.0,
            organization_score=5.0,
            presentation_score=5.0,
            overall_score=5.0,
            strengths=[],
            improvements=["解析失败"],
            reasoning=f"无法解析评估结果: {result[:200]}..."
        )

class RACEEvaluator:
    """RACE评估框架主控制器"""

    def __init__(self, model_name: str = "gemini-2.0-flash"):
        """初始化RACE评估器"""
        self.model_name = model_name
        self.comprehensiveness_evaluator = ComprehensivenessEvaluator(model_name)
        self.insight_depth_evaluator = InsightDepthEvaluator(model_name)
        self.instruction_following_evaluator = InstructionFollowingEvaluator(model_name)
        self.readability_evaluator = ReadabilityEvaluator(model_name)

        # 默认权重配置
        self.weights = {
            "comprehensiveness": 0.25,
            "insight_depth": 0.30,
            "instruction_following": 0.25,
            "readability": 0.20
        }

    async def evaluate(self, evaluation_input: EvaluationInput) -> RACEScore:
        """
        执行完整的RACE评估

        Args:
            evaluation_input: 评估输入数据

        Returns:
            RACE评估总分
        """
        print("开始RACE评估...")

        # 并行执行四个维度的评估
        tasks = [
            self.comprehensiveness_evaluator.evaluate(
                evaluation_input.content, evaluation_input.content_type
            ),
            self.insight_depth_evaluator.evaluate(
                evaluation_input.content, evaluation_input.content_type
            ),
            self.instruction_following_evaluator.evaluate(
                evaluation_input.content, evaluation_input.task_requirements,
                evaluation_input.content_type
            ),
            self.readability_evaluator.evaluate(
                evaluation_input.content, evaluation_input.content_type
            )
        ]

        results = await asyncio.gather(*tasks)

        comprehensiveness, insight_depth, instruction_following, readability = results

        # 计算加权总分
        overall_score = (
            comprehensiveness.overall_score * self.weights["comprehensiveness"] +
            insight_depth.overall_score * self.weights["insight_depth"] +
            instruction_following.overall_score * self.weights["instruction_following"] +
            readability.overall_score * self.weights["readability"]
        )

        # 生成总体评价摘要
        summary = self._generate_summary(
            comprehensiveness, insight_depth, instruction_following, readability, overall_score
        )

        return RACEScore(
            comprehensiveness=comprehensiveness,
            insight_depth=insight_depth,
            instruction_following=instruction_following,
            readability=readability,
            overall_score=round(overall_score, 2),
            weighted_breakdown=self.weights,
            summary=summary
        )

    def _generate_summary(self, comp: ComprehensivenessScore, insight: InsightDepthScore,
                         instr: InstructionFollowingScore, read: ReadabilityScore,
                         overall: float) -> str:
        """生成总体评价摘要"""
        score_level = "优秀" if overall >= 8.0 else "良好" if overall >= 6.0 else "需要改进"

        summary = f"""RACE评估结果：总体得分 {overall:.1f} 分（{score_level}）

维度表现：
• 全面性：{comp.overall_score:.1f} 分 - 覆盖主题 {len(comp.coverage_topics)} 个
• 洞察力/深度：{insight.overall_score:.1f} 分 - 识别关键洞察 {len(insight.key_insights)} 个  
• 指令遵循：{instr.overall_score:.1f} 分 - 遵循要求 {len(instr.followed_requirements)} 个
• 可读性：{read.overall_score:.1f} 分 - 优点 {len(read.strengths)} 个

主要优势：{', '.join(comp.coverage_topics[:3]) if comp.coverage_topics else '待评估'}
改进空间：{', '.join(instr.missed_requirements[:3]) if instr.missed_requirements else '无明显问题'}"""

        return summary
