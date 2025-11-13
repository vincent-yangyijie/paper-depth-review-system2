#!/usr/bin/env python3
"""
DeepBench HTML评估报告生成器
"""

import os
import json
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

class HTMLReportGenerator:
    """HTML评估报告生成器"""

    def __init__(self):
        """初始化生成器"""
        self.template_dir = Path(__file__).parent / "templates"
        self.template_dir.mkdir(exist_ok=True)

    def generate_report(self, evaluation_result: Dict[str, Any],
                       output_path: str = "evaluation_report.html") -> str:
        """
        生成HTML评估报告

        Args:
            evaluation_result: 评估结果字典
            output_path: 输出文件路径

        Returns:
            生成的HTML文件路径
        """
        html_content = self._build_html_content(evaluation_result)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)

        print(f"✅ HTML评估报告已生成: {output_path}")
        return output_path

    def _build_html_content(self, result: Dict[str, Any]) -> str:
        """构建HTML内容"""
        # 提取评估数据
        race_score = result.get('race_score', {})
        fact_score = result.get('fact_score', {})
        combined_score = result.get('combined_score', 0)

        # 计算等级
        grade_info = self._calculate_grade(combined_score)

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DeepBench学术论文评估报告</title>
    <style>
        {self._get_css_styles()}
    </style>
</head>
<body>
    <div class="container">
        {self._build_header(result, grade_info)}
        {self._build_summary_section(result, grade_info)}
        {self._build_race_section(race_score)}
        {self._build_fact_section(fact_score)}
        {self._build_recommendations_section(race_score, fact_score)}
        {self._build_footer()}
    </div>

    <script>
        {self._get_javascript()}
    </script>
</body>
</html>"""
        return html

    def _build_header(self, result: Dict[str, Any], grade_info: Dict[str, str]) -> str:
        """构建页头"""
        metadata = result.get('input_data', {}).get('metadata', {})

        return f"""
        <header class="header">
            <div class="header-content">
                <div class="logo-section">
                    <h1>🔬 DeepBench</h1>
                    <p>学术论文智能评估系统</p>
                </div>
                <div class="grade-badge grade-{grade_info['class']}">
                    <div class="grade-icon">{grade_info['icon']}</div>
                    <div class="grade-text">
                        <div class="grade-label">{grade_info['label']}</div>
                        <div class="grade-score">{result.get('combined_score', 0):.1f}/10</div>
                    </div>
                </div>
            </div>

            <div class="paper-info">
                <h2>{metadata.get('title', '论文标题')}</h2>
                <div class="paper-meta">
                    <span class="author">作者: {', '.join(metadata.get('authors', []))}</span>
                    <span class="journal">期刊: {metadata.get('journal', '期刊名称')}</span>
                    <span class="year">年份: {metadata.get('year', '出版年份')}</span>
                    <span class="field">领域: {metadata.get('field', '研究领域')}</span>
                </div>
            </div>
        </header>"""

    def _build_summary_section(self, result: Dict[str, Any], grade_info: Dict[str, str]) -> str:
        """构建摘要部分"""
        race_score = result.get('race_score', {})
        fact_score = result.get('fact_score', {})
        combined_score = result.get('combined_score', 0)

        return f"""
        <section class="summary-section">
            <h3>📊 评估概览</h3>
            <div class="score-overview">
                <div class="score-card">
                    <div class="score-label">RACE得分</div>
                    <div class="score-value">{race_score.get('overall_score', 0):.1f}/10</div>
                    <div class="score-desc">质量评估</div>
                </div>
                <div class="score-card">
                    <div class="score-label">FACT得分</div>
                    <div class="score-value">{fact_score.get('overall_score', 0):.1f}/10</div>
                    <div class="score-desc">引用评估</div>
                </div>
                <div class="score-card score-main">
                    <div class="score-label">综合得分</div>
                    <div class="score-value">{combined_score:.1f}/10</div>
                    <div class="score-desc">{grade_info['description']}</div>
                </div>
            </div>

            <div class="evaluation-time">
                <span>评估时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</span>
                <span>处理时间: {result.get('processing_time', 0):.1f}秒</span>
            </div>
        </section>"""

    def _build_race_section(self, race_score: Dict[str, Any]) -> str:
        """构建RACE评估部分"""
        if not race_score:
            return ""

        comprehensiveness = race_score.get('comprehensiveness', {})
        insight_depth = race_score.get('insight_depth', {})
        instruction_following = race_score.get('instruction_following', {})
        readability = race_score.get('readability', {})

        return f"""
        <section class="race-section">
            <h3>🎯 RACE评估详情 (报告质量评估)</h3>

            <div class="dimension-grid">
                {self._build_dimension_card('📚 全面性', comprehensiveness, 'comprehensiveness')}
                {self._build_dimension_card('🔍 洞察力/深度', insight_depth, 'insight_depth')}
                {self._build_dimension_card('📝 指令遵循', instruction_following, 'instruction_following')}
                {self._build_dimension_card('📖 可读性', readability, 'readability')}
            </div>

            <div class="summary-box">
                <h4>总体评价</h4>
                <p>{race_score.get('summary', '暂无评价')}</p>
            </div>
        </section>"""

    def _build_fact_section(self, fact_score: Dict[str, Any]) -> str:
        """构建FACT评估部分"""
        if not fact_score:
            return ""

        extraction = fact_score.get('statement_extraction', {})
        deduplication = fact_score.get('deduplication', {})
        metrics = fact_score.get('citation_metrics', {})

        return f"""
        <section class="fact-section">
            <h3>🔍 FACT评估详情 (事实与引用评估)</h3>

            <div class="fact-stats">
                <div class="stat-card">
                    <div class="stat-icon">📝</div>
                    <div class="stat-content">
                        <div class="stat-value">{extraction.get('total_extracted', 0)}</div>
                        <div class="stat-label">提取声明数</div>
                    </div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">🔄</div>
                    <div class="stat-content">
                        <div class="stat-value">{deduplication.get('duplicates_removed', 0)}</div>
                        <div class="stat-label">移除重复</div>
                    </div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">📊</div>
                    <div class="stat-content">
                        <div class="stat-value">{metrics.get('citation_accuracy', 0):.1%}</div>
                        <div class="stat-label">引用准确率</div>
                    </div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">✅</div>
                    <div class="stat-content">
                        <div class="stat-value">{metrics.get('valid_citations', 0)}</div>
                        <div class="stat-label">有效引用</div>
                    </div>
                </div>
            </div>

            <div class="summary-box">
                <h4>评估总结</h4>
                <p>{fact_score.get('summary', '暂无评价')}</p>
            </div>
        </section>"""

    def _build_recommendations_section(self, race_score: Dict[str, Any],
                                     fact_score: Dict[str, Any]) -> str:
        """构建建议部分"""
        recommendations = []

        # 从RACE评估中提取建议
        if race_score:
            instruction_following = race_score.get('instruction_following', {})
            readability = race_score.get('readability', {})

            missed_reqs = instruction_following.get('missed_requirements', [])
            improvements = readability.get('improvements', [])

            recommendations.extend(missed_reqs[:3])
            recommendations.extend(improvements[:3])

        # 从FACT评估中提取建议
        if fact_score:
            metrics = fact_score.get('citation_metrics', {})
            accuracy = metrics.get('citation_accuracy', 1.0)
            if accuracy < 0.8:
                recommendations.append("提高引用准确性，检查引用来源的可靠性")

        if not recommendations:
            recommendations = ["论文整体质量良好，建议继续保持当前的研究标准"]

        recommendations_html = "\n".join(f"<li>{rec}</li>" for rec in recommendations)

        return f"""
        <section class="recommendations-section">
            <h3>💡 改进建议</h3>
            <ul class="recommendations-list">
                {recommendations_html}
            </ul>
        </section>"""

    def _build_footer(self) -> str:
        """构建页脚"""
        return """
        <footer class="footer">
            <div class="footer-content">
                <p>Generated by DeepBench - 学术论文智能评估系统</p>
                <p>基于RACE和FACT评估框架 | Powered by Google Gemini AI</p>
            </div>
        </footer>"""

    def _build_dimension_card(self, title: str, dimension_data: Dict[str, Any],
                            dimension_key: str) -> str:
        """构建维度卡片"""
        score = dimension_data.get('overall_score', 0)
        reasoning = dimension_data.get('reasoning', '暂无详细评价')

        # 维度特定的详细信息
        details = self._get_dimension_details(dimension_key, dimension_data)

        return f"""
        <div class="dimension-card">
            <div class="dimension-header">
                <h4>{title}</h4>
                <div class="dimension-score">{score:.1f}/10</div>
            </div>
            <div class="dimension-details">
                {details}
            </div>
            <div class="dimension-reasoning">
                <p>{reasoning[:100]}...</p>
            </div>
        </div>"""

    def _get_dimension_details(self, dimension_key: str, data: Dict[str, Any]) -> str:
        """获取维度详细信息"""
        if dimension_key == 'comprehensiveness':
            breadth = data.get('breadth_score', 0)
            depth = data.get('depth_score', 0)
            topics = data.get('coverage_topics', [])
            return f"""
                <div class="detail-item">广度得分: {breadth:.1f}</div>
                <div class="detail-item">深度得分: {depth:.1f}</div>
                <div class="detail-item">覆盖主题: {len(topics)} 个</div>
            """
        elif dimension_key == 'insight_depth':
            analysis = data.get('analysis_quality', 0)
            insight = data.get('insight_generation', 0)
            key_insights = data.get('key_insights', [])
            return f"""
                <div class="detail-item">分析质量: {analysis:.1f}</div>
                <div class="detail-item">洞察生成: {insight:.1f}</div>
                <div class="detail-item">关键洞察: {len(key_insights)} 个</div>
            """
        elif dimension_key == 'instruction_following':
            followed = len(data.get('followed_requirements', []))
            missed = len(data.get('missed_requirements', []))
            return f"""
                <div class="detail-item">遵循要求: {followed} 个</div>
                <div class="detail-item">遗漏要求: {missed} 个</div>
            """
        elif dimension_key == 'readability':
            clarity = data.get('clarity_score', 0)
            organization = data.get('organization_score', 0)
            strengths = len(data.get('strengths', []))
            return f"""
                <div class="detail-item">清晰度: {clarity:.1f}</div>
                <div class="detail-item">组织性: {organization:.1f}</div>
                <div class="detail-item">优点: {strengths} 个</div>
            """
        return ""

    def _calculate_grade(self, score: float) -> Dict[str, str]:
        """计算等级信息"""
        if score >= 8.5:
            return {
                'class': 'excellent',
                'icon': '🏆',
                'label': '优秀',
                'description': 'Excellent - 高质量学术论文'
            }
        elif score >= 7.0:
            return {
                'class': 'good',
                'icon': '✅',
                'label': '良好',
                'description': 'Good - 达到学术标准'
            }
        elif score >= 5.5:
            return {
                'class': 'satisfactory',
                'icon': '⚠️',
                'label': '及格',
                'description': 'Satisfactory - 需要改进'
            }
        else:
            return {
                'class': 'needs_improvement',
                'icon': '❌',
                'label': '需改进',
                'description': 'Needs Improvement - 重大修订'
            }

    def _get_css_styles(self) -> str:
        """获取CSS样式"""
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            box-shadow: 0 0 30px rgba(0,0,0,0.1);
            min-height: 100vh;
        }

        .header {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            color: white;
            padding: 2rem;
            text-align: center;
        }

        .header-content {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
        }

        .logo-section h1 {
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
        }

        .grade-badge {
            display: flex;
            align-items: center;
            background: rgba(255,255,255,0.2);
            padding: 1rem;
            border-radius: 15px;
            backdrop-filter: blur(10px);
        }

        .grade-icon {
            font-size: 2rem;
            margin-right: 1rem;
        }

        .grade-text {
            text-align: left;
        }

        .grade-label {
            font-size: 1.2rem;
            font-weight: bold;
        }

        .grade-score {
            font-size: 1.8rem;
            font-weight: bold;
        }

        .paper-info h2 {
            font-size: 1.8rem;
            margin-bottom: 1rem;
        }

        .paper-meta {
            display: flex;
            gap: 2rem;
            justify-content: center;
            flex-wrap: wrap;
        }

        .paper-meta span {
            background: rgba(255,255,255,0.2);
            padding: 0.5rem 1rem;
            border-radius: 20px;
            font-size: 0.9rem;
        }

        section {
            padding: 2rem;
            border-bottom: 1px solid #eee;
        }

        h3 {
            color: #2c3e50;
            margin-bottom: 1.5rem;
            font-size: 1.5rem;
        }

        .score-overview {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
            margin-bottom: 1rem;
        }

        .score-card {
            background: #f8f9fa;
            padding: 1.5rem;
            border-radius: 10px;
            text-align: center;
            border: 2px solid transparent;
        }

        .score-card.score-main {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            transform: scale(1.05);
        }

        .score-label {
            font-size: 0.9rem;
            margin-bottom: 0.5rem;
            opacity: 0.8;
        }

        .score-value {
            font-size: 2rem;
            font-weight: bold;
            margin-bottom: 0.5rem;
        }

        .score-desc {
            font-size: 0.8rem;
            opacity: 0.7;
        }

        .evaluation-time {
            text-align: center;
            color: #666;
            font-size: 0.9rem;
        }

        .dimension-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2rem;
        }

        .dimension-card {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 1.5rem;
            border-left: 4px solid #667eea;
        }

        .dimension-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
        }

        .dimension-header h4 {
            color: #2c3e50;
            margin: 0;
        }

        .dimension-score {
            font-size: 1.5rem;
            font-weight: bold;
            color: #667eea;
        }

        .dimension-details {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 0.5rem;
            margin-bottom: 1rem;
        }

        .detail-item {
            background: white;
            padding: 0.5rem;
            border-radius: 5px;
            font-size: 0.9rem;
            text-align: center;
        }

        .dimension-reasoning p {
            font-size: 0.9rem;
            color: #666;
            margin: 0;
        }

        .fact-stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 1rem;
            margin-bottom: 2rem;
        }

        .stat-card {
            background: #f8f9fa;
            padding: 1rem;
            border-radius: 10px;
            text-align: center;
            display: flex;
            align-items: center;
            gap: 1rem;
        }

        .stat-icon {
            font-size: 1.5rem;
        }

        .stat-content {
            text-align: left;
        }

        .stat-value {
            font-size: 1.2rem;
            font-weight: bold;
            color: #667eea;
        }

        .stat-label {
            font-size: 0.8rem;
            color: #666;
        }

        .summary-box {
            background: #e8f4fd;
            border-left: 4px solid #667eea;
            padding: 1.5rem;
            border-radius: 0 10px 10px 0;
        }

        .summary-box h4 {
            color: #2c3e50;
            margin-bottom: 1rem;
        }

        .recommendations-list {
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            padding: 1.5rem;
            border-radius: 0 10px 10px 0;
        }

        .recommendations-list li {
            margin-bottom: 0.5rem;
            padding-left: 1rem;
            position: relative;
        }

        .recommendations-list li:before {
            content: "💡";
            position: absolute;
            left: -5px;
            top: 0;
        }

        .footer {
            background: #2c3e50;
            color: white;
            text-align: center;
            padding: 2rem;
        }

        .footer-content p {
            margin: 0.5rem 0;
            opacity: 0.8;
            font-size: 0.9rem;
        }

        @media (max-width: 768px) {
            .header-content {
                flex-direction: column;
                gap: 1rem;
            }

            .paper-meta {
                flex-direction: column;
                gap: 0.5rem;
            }

            .dimension-grid {
                grid-template-columns: 1fr;
            }

            .score-overview {
                grid-template-columns: 1fr;
            }
        }
        """

    def _get_javascript(self) -> str:
        """获取JavaScript代码"""
        return """
        // 添加一些交互效果
        document.addEventListener('DOMContentLoaded', function() {
            // 为分数卡片添加悬停效果
            const scoreCards = document.querySelectorAll('.score-card');
            scoreCards.forEach(card => {
                card.addEventListener('mouseenter', function() {
                    this.style.transform = 'translateY(-5px)';
                    this.style.boxShadow = '0 10px 20px rgba(0,0,0,0.1)';
                });

                card.addEventListener('mouseleave', function() {
                    this.style.transform = 'translateY(0)';
                    this.style.boxShadow = 'none';
                });
            });

            // 为维度卡片添加点击展开/收起功能
            const dimensionCards = document.querySelectorAll('.dimension-card');
            dimensionCards.forEach(card => {
                const header = card.querySelector('.dimension-header');
                const details = card.querySelector('.dimension-details');
                const reasoning = card.querySelector('.dimension-reasoning');

                header.addEventListener('click', function() {
                    const isExpanded = details.style.display !== 'none';
                    details.style.display = isExpanded ? 'none' : 'grid';
                    reasoning.style.display = isExpanded ? 'none' : 'block';
                });
            });
        });
        """
