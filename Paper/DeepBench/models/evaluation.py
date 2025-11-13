"""
DeepBench评估系统数据模型
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from datetime import datetime
from enum import Enum

class EvaluationType(str, Enum):
    """评估类型枚举"""
    RACE = "race"
    FACT = "fact"
    COMBINED = "combined"

class EvaluationStatus(str, Enum):
    """评估状态枚举"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

# RACE评估相关模型

class ComprehensivenessScore(BaseModel):
    """全面性评分"""
    breadth_score: float  # 覆盖广度得分 (0-10)
    depth_score: float  # 覆盖深度得分 (0-10)
    overall_score: float  # 综合得分 (0-10)
    coverage_topics: List[str]  # 覆盖的主题列表
    missing_topics: List[str]  # 缺失的主题列表
    reasoning: str  # 评分理由

class InsightDepthScore(BaseModel):
    """洞察力/深度评分"""
    analysis_quality: float  # 分析质量得分 (0-10)
    insight_generation: float  # 洞察生成得分 (0-10)
    critical_thinking: float  # 批判性思维得分 (0-10)
    overall_score: float  # 综合得分 (0-10)
    key_insights: List[str]  # 关键洞察点
    reasoning: str  # 评分理由

class InstructionFollowingScore(BaseModel):
    """指令遵循评分"""
    requirement_adherence: float  # 要求遵循得分 (0-10)
    task_completion: float  # 任务完成得分 (0-10)
    specification_compliance: float  # 规范符合得分 (0-10)
    overall_score: float  # 综合得分 (0-10)
    followed_requirements: List[str]  # 遵循的要求
    missed_requirements: List[str]  # 遗漏的要求
    reasoning: str  # 评分理由

class ReadabilityScore(BaseModel):
    """可读性评分"""
    clarity_score: float  # 清晰度得分 (0-10)
    organization_score: float  # 组织性得分 (0-10)
    presentation_score: float  # 呈现质量得分 (0-10)
    overall_score: float  # 综合得分 (0-10)
    strengths: List[str]  # 优点
    improvements: List[str]  # 改进建议
    reasoning: str  # 评分理由

class RACEScore(BaseModel):
    """RACE评估总分"""
    comprehensiveness: ComprehensivenessScore
    insight_depth: InsightDepthScore
    instruction_following: InstructionFollowingScore
    readability: ReadabilityScore
    overall_score: float  # 加权总分 (0-10)
    weighted_breakdown: Dict[str, float]  # 各维度权重
    summary: str  # 总体评价摘要

# FACT评估相关模型

class StatementURLPair(BaseModel):
    """声明-URL对"""
    statement: str  # 事实声明
    url: str  # 引用来源URL
    confidence: float  # 提取置信度 (0-1)
    statement_type: str  # 声明类型 (factual, analytical, etc.)

class DeduplicationResult(BaseModel):
    """去重处理结果"""
    original_pairs: List[StatementURLPair]  # 原始声明-URL对
    unique_pairs: List[StatementURLPair]  # 去重后的唯一对
    duplicates_removed: int  # 移除的重复数量
    deduplication_method: str  # 去重方法 (semantic, exact, etc.)

class VerificationResult(BaseModel):
    """支持验证结果"""
    statement_url_pair: StatementURLPair
    is_supported: bool  # 是否得到支持
    support_strength: float  # 支持强度 (0-1)
    verification_method: str  # 验证方法 (web_crawl, llm_judgment, etc.)
    evidence_found: List[str]  # 找到的证据
    reasoning: str  # 验证理由

class CitationMetrics(BaseModel):
    """引用指标"""
    total_statements: int  # 总声明数
    verified_statements: int  # 已验证声明数
    citation_accuracy: float  # 引用准确率 (0-1)
    valid_citations: int  # 有效引用数
    invalid_citations: int  # 无效引用数
    average_support_strength: float  # 平均支持强度
    coverage_score: float  # 覆盖度得分 (0-1)

class FACTScore(BaseModel):
    """FACT评估总分"""
    statement_extraction: Dict[str, Any]  # 声明提取统计
    deduplication: DeduplicationResult
    verification_results: List[VerificationResult]
    citation_metrics: CitationMetrics
    overall_score: float  # 综合得分 (0-10)
    summary: str  # 总体评价摘要

# 综合评估模型

class EvaluationInput(BaseModel):
    """评估输入"""
    content: str  # 待评估内容
    content_type: str  # 内容类型 (report, paper, analysis, etc.)
    evaluation_type: EvaluationType  # 评估类型
    task_requirements: Optional[List[str]] = None  # 任务要求
    reference_urls: Optional[List[str]] = None  # 参考URL列表
    metadata: Optional[Dict[str, Any]] = None  # 元数据

class EvaluationResult(BaseModel):
    """评估结果"""
    evaluation_id: str
    input_data: EvaluationInput
    race_score: Optional[RACEScore] = None
    fact_score: Optional[FACTScore] = None
    combined_score: Optional[float] = None  # 综合得分
    status: EvaluationStatus
    created_at: datetime
    completed_at: Optional[datetime] = None
    processing_time: Optional[float] = None  # 处理时间(秒)
    error_message: Optional[str] = None

class EvaluationSession(BaseModel):
    """评估会话"""
    session_id: str
    created_at: datetime
    evaluations: List[EvaluationResult] = []
    status: str = "active"
