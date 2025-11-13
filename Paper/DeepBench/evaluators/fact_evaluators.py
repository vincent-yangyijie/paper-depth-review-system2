"""
FACT评估框架实现
评估信息检索和基础能力
"""

from typing import List, Dict, Any, Optional
import asyncio
import os
import re
import requests
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
from crewai import Agent, Task, Crew

from models.evaluation import (
    StatementURLPair, DeduplicationResult, VerificationResult,
    CitationMetrics, FACTScore, EvaluationInput
)

class GeminiLLM:
    """占位类（保留历史结构，不再直接使用）"""
    def __init__(self, model_name: str = "gemini-2.0-flash"):
        self.model_name = model_name

class StatementExtractor:
    """声明-URL提取器"""

    def __init__(self, model_name: str = "gemini-2.0-flash"):
        """初始化提取器"""
        gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if gemini_key:
            os.environ["GEMINI_API_KEY"] = gemini_key

        self.llm = f"gemini/{model_name}"

        self.agent = Agent(
            role="事实声明提取专家",
            goal="从文本中提取事实声明及其引用来源",
            backstory="""您是一位信息检索和事实核查专家，擅长从学术内容中识别具体的事实声明。
            您能够区分事实陈述、观点表达和推测性内容，并提取相关的引用来源。
            您注重声明的准确性和来源的可验证性。""",
            llm=self.llm,
            verbose=True
        )

    async def extract(self, content: str, reference_urls: Optional[List[str]] = None) -> List[StatementURLPair]:
        """
        从内容中提取声明-URL对

        Args:
            content: 待分析内容
            reference_urls: 参考URL列表

        Returns:
            声明-URL对列表
        """
        extraction_prompt = self._build_extraction_prompt(content, reference_urls)

        task = Task(
            description=extraction_prompt,
            agent=self.agent,
            expected_output="""请按以下JSON格式返回提取结果：
            [
                {
                    "statement": "具体的事实声明",
                    "url": "引用来源URL",
                    "confidence": 0.85,
                    "statement_type": "factual"
                },
                {
                    "statement": "另一个事实声明",
                    "url": "另一个来源URL",
                    "confidence": 0.92,
                    "statement_type": "analytical"
                }
            ]"""
        )

        crew = Crew(agents=[self.agent], tasks=[task], verbose=True)

        try:
            result = await asyncio.get_event_loop().run_in_executor(None, crew.kickoff)
            return self._parse_result(str(result))
        except Exception as e:
            print(f"声明提取失败: {str(e)}")
            return []

    def _build_extraction_prompt(self, content: str, reference_urls: Optional[List[str]]) -> str:
        """构建提取提示词"""
        truncated_content = content[:4000] + "..." if len(content) > 4000 else content

        # 过滤有效的论文URL（排除期刊主页）
        valid_urls = []
        if reference_urls:
            for url in reference_urls:
                # 只保留看起来像是具体论文的URL
                if ('science/article' in url or
                    'mdpi.com' in url or
                    'doi.org' in url or
                    'article' in url):
                    valid_urls.append(url)

        urls_text = ""
        if valid_urls:
            urls_text = "\n有效的论文URL列表（已过滤期刊主页）：\n" + "\n".join(f"- {url}" for url in valid_urls)
        elif reference_urls:
            # 如果没有有效的论文URL，使用所有提供的URL
            urls_text = "\n提供的参考URL列表：\n" + "\n".join(f"- {url}" for url in reference_urls)

        prompt = f"""请从以下学术内容中提取具体的事实声明，并为每个声明分配最合适的引用来源URL：

内容：
{truncated_content}

{urls_text}

提取要求：
1. 只提取包含明确引用的事实声明（如[1]、[2]等）
2. 为每个声明从提供的URL列表中选择最相关的URL
3. 优先使用具体的论文URL，避免使用期刊主页
4. 如果有多个有效URL可用，为不同声明使用不同的URL
5. 评估提取的置信度（0-1之间）
6. 分类声明类型：factual（事实）、analytical（分析）、methodological（方法论）

重要注意事项：
- 避免使用期刊主页URL进行验证（如journal homepage）
- 优先选择包含"science/article"或具体论文标识符的URL
- 如果没有完美的URL匹配，可以使用最相关的可用URL
- 确保声明与其引用的实际来源相关

请提取有意义的事实声明，并正确映射到相应的引用来源。"""

        return prompt

    def _parse_result(self, result: str) -> List[StatementURLPair]:
        """解析提取结果"""
        try:
            import json
            import re

            json_match = re.search(r'\[.*\]', result, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                pairs = []
                for item in data:
                    if isinstance(item, dict):
                        pairs.append(StatementURLPair(
                            statement=item.get('statement', ''),
                            url=item.get('url', ''),
                            confidence=float(item.get('confidence', 0.5)),
                            statement_type=item.get('statement_type', 'factual')
                        ))
                return pairs
            else:
                return []
        except Exception as e:
            print(f"解析提取结果失败: {str(e)}")
            return []

class DeduplicationProcessor:
    """去重处理器"""

    def __init__(self):
        """初始化去重处理器"""
        self.methods = {
            "semantic": self._semantic_deduplication,
            "exact": self._exact_deduplication,
            "combined": self._combined_deduplication
        }

    def deduplicate(self, pairs: List[StatementURLPair],
                   method: str = "combined") -> DeduplicationResult:
        """
        对声明-URL对进行去重处理

        Args:
            pairs: 原始声明-URL对列表
            method: 去重方法 (semantic, exact, combined)

        Returns:
            去重结果
        """
        if method not in self.methods:
            method = "combined"

        deduplication_func = self.methods[method]
        unique_pairs = deduplication_func(pairs)

        return DeduplicationResult(
            original_pairs=pairs,
            unique_pairs=unique_pairs,
            duplicates_removed=len(pairs) - len(unique_pairs),
            deduplication_method=method
        )

    def _exact_deduplication(self, pairs: List[StatementURLPair]) -> List[StatementURLPair]:
        """精确匹配去重"""
        seen_statements = set()
        unique_pairs = []

        for pair in pairs:
            statement_key = pair.statement.strip().lower()
            if statement_key not in seen_statements:
                seen_statements.add(statement_key)
                unique_pairs.append(pair)

        return unique_pairs

    def _semantic_deduplication(self, pairs: List[StatementURLPair]) -> List[StatementURLPair]:
        """语义去重（简化版）"""
        # 这里使用简单的相似度检查，实际应用中可以使用更复杂的语义相似度模型
        unique_pairs = []

        for pair in pairs:
            is_duplicate = False
            for existing in unique_pairs:
                # 简单的相似度检查：如果两个声明有80%的词汇重叠，认为重复
                if self._calculate_overlap(pair.statement, existing.statement) > 0.8:
                    is_duplicate = True
                    break

            if not is_duplicate:
                unique_pairs.append(pair)

        return unique_pairs

    def _combined_deduplication(self, pairs: List[StatementURLPair]) -> List[StatementURLPair]:
        """组合去重：先精确匹配，再语义去重"""
        # 先进行精确去重
        exact_unique = self._exact_deduplication(pairs)
        # 再进行语义去重
        semantic_unique = self._semantic_deduplication(exact_unique)

        return semantic_unique

    def _calculate_overlap(self, text1: str, text2: str) -> float:
        """计算两个文本的词汇重叠度"""
        words1 = set(re.findall(r'\b\w+\b', text1.lower()))
        words2 = set(re.findall(r'\b\w+\b', text2.lower()))

        if not words1 or not words2:
            return 0.0

        intersection = words1.intersection(words2)
        union = words1.union(words2)

        return len(intersection) / len(union) if union else 0.0

class WebVerifier:
    """网络验证器"""

    def __init__(self, timeout: int = 10):
        """初始化验证器"""
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def verify_statement(self, pair: StatementURLPair) -> VerificationResult:
        """
        验证单个声明-URL对

        Args:
            pair: 声明-URL对

        Returns:
            验证结果
        """
        try:
            # 获取网页内容
            response = self.session.get(pair.url, timeout=self.timeout)
            response.raise_for_status()

            # 解析HTML内容
            soup = BeautifulSoup(response.content, 'html.parser')

            # 提取文本内容
            text_content = soup.get_text()

            # 检查声明是否在网页中出现
            is_supported, support_strength, evidence = self._check_statement_support(
                pair.statement, text_content, pair.url
            )

            return VerificationResult(
                statement_url_pair=pair,
                is_supported=is_supported,
                support_strength=support_strength,
                verification_method="web_crawl",
                evidence_found=evidence,
                reasoning=self._generate_reasoning(is_supported, support_strength, evidence)
            )

        except Exception as e:
            return VerificationResult(
                statement_url_pair=pair,
                is_supported=False,
                support_strength=0.0,
                verification_method="web_crawl",
                evidence_found=[],
                reasoning=f"验证失败: {str(e)}"
            )

    def _check_statement_support(self, statement: str, page_text: str, url: str) -> tuple:
        """
        检查声明是否得到网页支持

        Returns:
            (is_supported, support_strength, evidence)
        """
        # 清理文本
        page_text = page_text.lower()
        statement = statement.lower()

        # 移除标点符号和多余空格
        page_text = re.sub(r'[^\w\s]', ' ', page_text)
        statement = re.sub(r'[^\w\s]', ' ', statement)

        # 分词
        statement_words = set(statement.split())
        page_words = set(page_text.split())

        if not statement_words:
            return False, 0.0, []

        # 计算词汇重叠度
        overlap = statement_words.intersection(page_words)
        overlap_ratio = len(overlap) / len(statement_words)

        # 查找声明的精确匹配或近似匹配
        evidence = []
        if overlap_ratio > 0.7:  # 70%以上的词汇重叠
            evidence.append(f"词汇重叠度: {overlap_ratio:.2f}")
            evidence.append(f"重叠词汇: {', '.join(list(overlap)[:5])}")

        # 检查是否包含声明的关键词
        key_phrases = self._extract_key_phrases(statement)
        for phrase in key_phrases:
            if phrase.lower() in page_text:
                evidence.append(f"找到关键词: '{phrase}'")

        # 确定支持强度
        support_strength = min(overlap_ratio * 1.2, 1.0)  # 给予一点权重加成
        is_supported = support_strength > 0.5  # 50%以上认为得到支持

        return is_supported, support_strength, evidence

    def _extract_key_phrases(self, statement: str) -> List[str]:
        """提取声明中的关键短语"""
        # 简单的关键短语提取：3-5个词的组合
        words = statement.split()
        phrases = []

        for i in range(len(words) - 2):
            if i + 3 <= len(words):
                phrases.append(' '.join(words[i:i+3]))
            if i + 4 <= len(words):
                phrases.append(' '.join(words[i:i+4]))
            if i + 5 <= len(words):
                phrases.append(' '.join(words[i:i+5]))

        return phrases[:10]  # 限制数量

    def _generate_reasoning(self, is_supported: bool, strength: float, evidence: List[str]) -> str:
        """生成验证理由"""
        status = "得到支持" if is_supported else "未得到充分支持"
        reasoning = f"声明{status}（支持强度: {strength:.2f}）"

        if evidence:
            reasoning += f"。证据: {'; '.join(evidence)}"
        else:
            reasoning += "。未找到相关证据"

        return reasoning

class LLMVerifier:
    """LLM验证器"""

    def __init__(self, model_name: str = "gemini-2.0-flash"):
        """初始化LLM验证器"""
        gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if gemini_key:
            os.environ["GEMINI_API_KEY"] = gemini_key

        self.llm = f"gemini/{model_name}"

        self.agent = Agent(
            role="事实验证专家",
            goal="使用LLM判断验证引用支持",
            backstory="""您是一位专业的事实核查员，擅长评估声明与来源内容的相关性和准确性。
            您会仔细分析声明的内容、来源的可信度，以及两者之间的逻辑关系。
            您注重验证的客观性和准确性。""",
            llm=self.llm,
            verbose=True
        )

    async def verify_statement(self, pair: StatementURLPair,
                              page_content: Optional[str] = None) -> VerificationResult:
        """
        使用LLM验证声明

        Args:
            pair: 声明-URL对
            page_content: 网页内容（可选）

        Returns:
            验证结果
        """
        verification_prompt = self._build_verification_prompt(pair, page_content)

        task = Task(
            description=verification_prompt,
            agent=self.agent,
            expected_output="""请按以下JSON格式返回验证结果：
            {
                "is_supported": true,
                "support_strength": 0.85,
                "evidence_found": ["证据1", "证据2"],
                "reasoning": "详细的验证理由"
            }"""
        )

        crew = Crew(agents=[self.agent], tasks=[task], verbose=True)

        try:
            result = await asyncio.get_event_loop().run_in_executor(None, crew.kickoff)
            parsed_result = self._parse_result(str(result))

            return VerificationResult(
                statement_url_pair=pair,
                is_supported=parsed_result["is_supported"],
                support_strength=parsed_result["support_strength"],
                verification_method="llm_judgment",
                evidence_found=parsed_result["evidence_found"],
                reasoning=parsed_result["reasoning"]
            )

        except Exception as e:
            return VerificationResult(
                statement_url_pair=pair,
                is_supported=False,
                support_strength=0.0,
                verification_method="llm_judgment",
                evidence_found=[],
                reasoning=f"LLM验证失败: {str(e)}"
            )

    def _build_verification_prompt(self, pair: StatementURLPair, page_content: Optional[str]) -> str:
        """构建验证提示词"""
        content_text = ""
        if page_content:
            truncated_content = page_content[:2000] + "..." if len(page_content) > 2000 else page_content
            content_text = f"\n来源网页内容：\n{truncated_content}"

        prompt = f"""请验证以下声明是否得到其引用来源的支持：

声明：{pair.statement}
来源URL：{pair.url}
{content_text}

请从以下方面进行验证：
1. 声明的准确性：声明内容是否正确？
2. 来源的相关性：URL内容是否支持该声明？
3. 支持的强度：支持程度如何（0-1）？
4. 具体证据：找到哪些支持性内容？

请提供客观、准确的验证结果。"""

        return prompt

    def _parse_result(self, result: str) -> Dict[str, Any]:
        """解析验证结果"""
        try:
            import json
            import re

            json_match = re.search(r'\{.*\}', result, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return {
                    "is_supported": bool(data.get('is_supported', False)),
                    "support_strength": float(data.get('support_strength', 0.0)),
                    "evidence_found": data.get('evidence_found', []),
                    "reasoning": data.get('reasoning', '')
                }
            else:
                return {
                    "is_supported": False,
                    "support_strength": 0.0,
                    "evidence_found": [],
                    "reasoning": "解析失败"
                }
        except Exception as e:
            print(f"解析验证结果失败: {str(e)}")
            return {
                "is_supported": False,
                "support_strength": 0.0,
                "evidence_found": [],
                "reasoning": f"解析错误: {str(e)}"
            }

class CitationMetricsCalculator:
    """引用指标计算器"""

    def calculate(self, verification_results: List[VerificationResult]) -> CitationMetrics:
        """
        计算引用指标

        Args:
            verification_results: 验证结果列表

        Returns:
            引用指标
        """
        if not verification_results:
            return CitationMetrics(
                total_statements=0,
                verified_statements=0,
                citation_accuracy=0.0,
                valid_citations=0,
                invalid_citations=0,
                average_support_strength=0.0,
                coverage_score=0.0
            )

        total_statements = len(verification_results)
        verified_statements = total_statements  # 假设所有声明都经过了验证

        # 计算引用准确率（得到支持的声明比例）
        supported_count = sum(1 for r in verification_results if r.is_supported)
        citation_accuracy = supported_count / total_statements if total_statements > 0 else 0.0

        # 计算有效和无效引用
        valid_citations = supported_count
        invalid_citations = total_statements - supported_count

        # 计算平均支持强度
        total_strength = sum(r.support_strength for r in verification_results)
        average_support_strength = total_strength / total_statements if total_statements > 0 else 0.0

        # 计算覆盖度得分（基于支持强度的加权平均）
        coverage_score = average_support_strength

        return CitationMetrics(
            total_statements=total_statements,
            verified_statements=verified_statements,
            citation_accuracy=citation_accuracy,
            valid_citations=valid_citations,
            invalid_citations=invalid_citations,
            average_support_strength=average_support_strength,
            coverage_score=coverage_score
        )

class FACTEvaluator:
    """FACT评估框架主控制器"""

    def __init__(self, model_name: str = "gemini-2.0-flash"):
        """初始化FACT评估器"""
        self.model_name = model_name
        self.statement_extractor = StatementExtractor(model_name)
        self.deduplication_processor = DeduplicationProcessor()
        self.web_verifier = WebVerifier()
        self.llm_verifier = LLMVerifier(model_name)
        self.metrics_calculator = CitationMetricsCalculator()

    async def evaluate(self, evaluation_input: EvaluationInput) -> FACTScore:
        """
        执行完整的FACT评估

        Args:
            evaluation_input: 评估输入数据

        Returns:
            FACT评估总分
        """
        print("开始FACT评估...")

        # 1. 声明-URL提取
        print("步骤1: 声明-URL提取")
        raw_pairs = await self.statement_extractor.extract(
            evaluation_input.content,
            evaluation_input.reference_urls
        )

        # 2. 去重处理
        print("步骤2: 去重处理")
        deduplication_result = self.deduplication_processor.deduplicate(
            raw_pairs, method="combined"
        )

        # 3. 支持验证
        print("步骤3: 支持验证")
        verification_results = []
        for pair in deduplication_result.unique_pairs[:10]:  # 限制验证数量以提高效率
            try:
                # 首先尝试网页验证
                web_result = self.web_verifier.verify_statement(pair)

                # 检查URL是否适合验证（不是期刊主页）
                is_journal_homepage = 'journals.elsevier.com' in pair.url or 'journal' in pair.url.lower()

                if is_journal_homepage:
                    # 对于期刊主页，跳过网页验证，直接使用LLM验证
                    print(f"跳过期刊主页验证: {pair.url}")
                    llm_result = await self.llm_verifier.verify_statement(pair)
                    final_result = VerificationResult(
                        statement_url_pair=pair,
                        is_supported=llm_result.is_supported,
                        support_strength=llm_result.support_strength,
                        verification_method="llm_only",
                        evidence_found=llm_result.evidence_found,
                        reasoning=f"期刊主页验证跳过，直接使用LLM结果: {llm_result.reasoning}"
                    )
                else:
                    # 对于具体论文URL，进行LLM验证以确保准确性
                    llm_result = await self.llm_verifier.verify_statement(pair, web_result.evidence_found if web_result.evidence_found else None)

                    # 优先使用LLM验证结果，因为它更智能
                    final_result = VerificationResult(
                        statement_url_pair=pair,
                        is_supported=llm_result.is_supported,
                        support_strength=llm_result.support_strength,
                        verification_method="llm_primary",
                        evidence_found=llm_result.evidence_found,
                        reasoning=f"LLM验证结果 (网页验证补充: {web_result.support_strength:.2f}): {llm_result.reasoning}"
                    )

                verification_results.append(final_result)
                print(f"声明验证完成: 支持强度 {final_result.support_strength:.2f}, 是否支持: {final_result.is_supported}")

            except Exception as e:
                print(f"验证声明失败: {str(e)}")
                # 创建失败的验证结果
                failed_result = VerificationResult(
                    statement_url_pair=pair,
                    is_supported=False,
                    support_strength=0.0,
                    verification_method="failed",
                    evidence_found=[],
                    reasoning=f"验证失败: {str(e)}"
                )
                verification_results.append(failed_result)

        # 4. 引用指标计算
        print("步骤4: 引用指标计算")
        citation_metrics = self.metrics_calculator.calculate(verification_results)

        # 计算总体得分
        overall_score = self._calculate_overall_score(citation_metrics)

        # 生成总结
        summary = self._generate_summary(
            len(raw_pairs), deduplication_result, verification_results, citation_metrics, overall_score
        )

        return FACTScore(
            statement_extraction={
                "total_extracted": len(raw_pairs),
                "extraction_method": "llm_based",
                "average_confidence": sum(p.confidence for p in raw_pairs) / len(raw_pairs) if raw_pairs else 0.0
            },
            deduplication=deduplication_result,
            verification_results=verification_results,
            citation_metrics=citation_metrics,
            overall_score=round(overall_score, 2),
            summary=summary
        )

    def _calculate_overall_score(self, metrics: CitationMetrics) -> float:
        """计算总体得分"""
        # 基于引用准确率和覆盖度得分的加权平均
        accuracy_weight = 0.6
        coverage_weight = 0.4

        overall_score = (
            metrics.citation_accuracy * accuracy_weight +
            metrics.coverage_score * coverage_weight
        )

        # 归一化到0-10分
        return min(overall_score * 10, 10.0)

    def _generate_summary(self, total_extracted: int, deduplication: DeduplicationResult,
                         verification: List[VerificationResult], metrics: CitationMetrics,
                         overall_score: float) -> str:
        """生成评估总结"""
        score_level = "优秀" if overall_score >= 8.0 else "良好" if overall_score >= 6.0 else "需要改进"

        summary = f"""FACT评估结果：总体得分 {overall_score:.1f} 分（{score_level}）

评估统计：
• 提取声明数：{total_extracted} 个
• 去重后声明数：{len(deduplication.unique_pairs)} 个（移除重复 {deduplication.duplicates_removed} 个）
• 验证声明数：{len(verification)} 个
• 引用准确率：{metrics.citation_accuracy:.1%}（{metrics.valid_citations}/{metrics.total_statements}）
• 平均支持强度：{metrics.average_support_strength:.2f}

质量指标：
• 信息检索质量：{"良好" if total_extracted > 0 else "不足"}
• 事实验证程度：{"充分" if len(verification) > 0 else "不足"}
• 引用可信度：{"高" if metrics.citation_accuracy > 0.8 else "中等" if metrics.citation_accuracy > 0.6 else "需改进"}"""

        return summary
