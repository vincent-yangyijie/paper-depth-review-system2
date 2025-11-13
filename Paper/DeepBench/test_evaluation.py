"""
DeepBench评估系统测试
"""

import asyncio
import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from models.evaluation import EvaluationInput, EvaluationType
from evaluators.race_evaluators import RACEEvaluator
from evaluators.fact_evaluators import FACTEvaluator

# 测试用的学术内容
SAMPLE_PAPER_CONTENT = """
三十米望远镜(TMT)热稳定性分析研究

摘要：
本文对三十米望远镜(TMT)在复杂热环境下的稳定性进行了深入分析。通过理论推导、工程仿真和实验验证相结合的方法，提出了优化设计方案。研究结果表明，通过改进镜面支撑结构和温度控制系统，可以有效提高TMT的光学性能稳定性。

引言：
大型光学望远镜如TMT在观测过程中会受到多种环境因素的影响，其中温度变化是影响光学系统稳定性的重要因素。本文针对TMT热稳定性问题展开研究。

研究方法：
1. 理论分析：基于热传导理论，建立TMT光学系统的热模型
2. 数值模拟：使用有限元方法进行热应力分析
3. 实验验证：搭建热环境模拟实验平台

主要发现：
研究发现，TMT主镜面温度梯度超过0.5℃/m时，会产生显著的热变形。通过优化镜面支撑结构，可以将温度梯度控制在0.2℃/m以内。实验结果验证了理论模型的准确性，相对误差小于5%。

结论：
本文提出的热稳定性优化方案为TMT的设计和运行提供了重要参考。通过理论推导、工程仿真和实验验证相结合的方法，确保了研究结论的可靠性。

参考文献：
[1] Thermal modeling environment for TMT. SPIE, 2018.
[2] High-resolution optical modeling of the Thirty Meter Telescope. SPIE, 2019.
"""

SAMPLE_REFERENCE_URLS = [
    "https://www.spie.org/Publications/Proceedings/Volume/10700",
    "https://www.tmt.org/",
    "https://iopscience.iop.org/article/10.1088/1538-3873/ab1c1f"
]

SAMPLE_REQUIREMENTS = [
    "分析TMT热稳定性问题",
    "提出优化设计方案",
    "通过实验验证理论模型",
    "确保研究结论的可靠性"
]

async def test_race_evaluation():
    """测试RACE评估"""
    print("=" * 50)
    print("测试RACE评估框架")
    print("=" * 50)

    try:
        # 创建评估输入
        evaluation_input = EvaluationInput(
            content=SAMPLE_PAPER_CONTENT,
            content_type="paper",
            evaluation_type=EvaluationType.RACE,
            task_requirements=SAMPLE_REQUIREMENTS,
            reference_urls=SAMPLE_REFERENCE_URLS
        )

        # 初始化评估器
        race_evaluator = RACEEvaluator()

        # 执行评估
        print("开始RACE评估...")
        race_score = await race_evaluator.evaluate(evaluation_input)

        # 输出结果
        print("\nRACE评估结果:")
        print(f"总体得分: {race_score.overall_score:.1f}/10")
        print(f"权重配置: {race_score.weighted_breakdown}")

        print("\n维度得分:")
        print(f"• 全面性: {race_score.comprehensiveness.overall_score:.1f}/10")
        print(f"  - 覆盖广度: {race_score.comprehensiveness.breadth_score:.1f}")
        print(f"  - 覆盖深度: {race_score.comprehensiveness.depth_score:.1f}")
        print(f"  - 覆盖主题: {len(race_score.comprehensiveness.coverage_topics)} 个")

        print(f"• 洞察力/深度: {race_score.insight_depth.overall_score:.1f}/10")
        print(f"  - 分析质量: {race_score.insight_depth.analysis_quality:.1f}")
        print(f"  - 洞察生成: {race_score.insight_depth.insight_generation:.1f}")
        print(f"  - 关键洞察: {len(race_score.insight_depth.key_insights)} 个")

        print(f"• 指令遵循: {race_score.instruction_following.overall_score:.1f}/10")
        print(f"  - 遵循要求: {len(race_score.instruction_following.followed_requirements)} 个")
        print(f"  - 遗漏要求: {len(race_score.instruction_following.missed_requirements)} 个")

        print(f"• 可读性: {race_score.readability.overall_score:.1f}/10")
        print(f"  - 优点: {len(race_score.readability.strengths)} 个")
        print(f"  - 改进建议: {len(race_score.readability.improvements)} 个")

        print(f"\n总体评价:\n{race_score.summary}")

        return True

    except Exception as e:
        print(f"RACE评估测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def test_fact_evaluation():
    """测试FACT评估"""
    print("\n" + "=" * 50)
    print("测试FACT评估框架")
    print("=" * 50)

    try:
        # 创建评估输入
        evaluation_input = EvaluationInput(
            content=SAMPLE_PAPER_CONTENT,
            content_type="paper",
            evaluation_type=EvaluationType.FACT,
            reference_urls=SAMPLE_REFERENCE_URLS
        )

        # 初始化评估器
        fact_evaluator = FACTEvaluator()

        # 执行评估
        print("开始FACT评估...")
        fact_score = await fact_evaluator.evaluate(evaluation_input)

        # 输出结果
        print("\nFACT评估结果:")
        print(f"总体得分: {fact_score.overall_score:.1f}/10")

        print("\n声明提取统计:")
        extraction_stats = fact_score.statement_extraction
        print(f"• 提取声明数: {extraction_stats['total_extracted']} 个")
        print(f"• 平均置信度: {extraction_stats['average_confidence']:.2f}")

        print("\n去重处理结果:")
        dedup = fact_score.deduplication
        print(f"• 原始声明数: {len(dedup.original_pairs)} 个")
        print(f"• 去重后声明数: {len(dedup.unique_pairs)} 个")
        print(f"• 移除重复数: {dedup.duplicates_removed} 个")
        print(f"• 去重方法: {dedup.deduplication_method}")

        print("\n引用指标:")
        metrics = fact_score.citation_metrics
        print(f"• 验证声明数: {metrics.verified_statements} 个")
        print(f"• 引用准确率: {metrics.citation_accuracy:.1%}")
        print(f"• 有效引用数: {metrics.valid_citations} 个")
        print(f"• 无效引用数: {metrics.invalid_citations} 个")
        print(f"• 平均支持强度: {metrics.average_support_strength:.2f}")
        print(f"• 覆盖度得分: {metrics.coverage_score:.2f}")

        print(f"\n总体评价:\n{fact_score.summary}")

        return True

    except Exception as e:
        print(f"FACT评估测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def test_combined_evaluation():
    """测试组合评估"""
    print("\n" + "=" * 50)
    print("测试组合评估（RACE + FACT）")
    print("=" * 50)

    try:
        # 创建评估输入
        evaluation_input = EvaluationInput(
            content=SAMPLE_PAPER_CONTENT,
            content_type="paper",
            evaluation_type=EvaluationType.COMBINED,
            task_requirements=SAMPLE_REQUIREMENTS,
            reference_urls=SAMPLE_REFERENCE_URLS
        )

        # 并行执行两种评估
        race_evaluator = RACEEvaluator()
        fact_evaluator = FACTEvaluator()

        print("开始并行评估...")
        race_task = race_evaluator.evaluate(evaluation_input)
        fact_task = fact_evaluator.evaluate(evaluation_input)

        race_score, fact_score = await asyncio.gather(race_task, fact_task)

        # 计算组合得分
        combined_score = (race_score.overall_score + fact_score.overall_score) / 2

        # 输出结果
        print("\n组合评估结果:")
        print(f"RACE得分: {race_score.overall_score:.1f}/10")
        print(f"FACT得分: {fact_score.overall_score:.1f}/10")
        print(f"组合得分: {combined_score:.1f}/10")

        print("\nRACE维度得分:")
        print(f"• 全面性: {race_score.comprehensiveness.overall_score:.1f}")
        print(f"• 洞察力: {race_score.insight_depth.overall_score:.1f}")
        print(f"• 指令遵循: {race_score.instruction_following.overall_score:.1f}")
        print(f"• 可读性: {race_score.readability.overall_score:.1f}")

        print("\nFACT指标:")
        print(f"• 引用准确率: {fact_score.citation_metrics.citation_accuracy:.1%}")
        print(f"• 覆盖度得分: {fact_score.citation_metrics.coverage_score:.2f}")

        return True

    except Exception as e:
        print(f"组合评估测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """主测试函数"""
    print("DeepBench评估系统测试")
    print("测试时间:", asyncio.get_event_loop().time())

    # 检查API密钥
    gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not gemini_key:
        print("错误: 未设置GEMINI_API_KEY或GOOGLE_API_KEY环境变量")
        print("请设置环境变量后重新运行测试")
        return

    print(f"API密钥状态: {'已设置' if gemini_key else '未设置'}")

    # 运行测试
    results = []
    results.append(await test_race_evaluation())
    results.append(await test_fact_evaluation())
    results.append(await test_combined_evaluation())

    # 输出测试总结
    print("\n" + "=" * 50)
    print("测试总结")
    print("=" * 50)
    print(f"总测试数: {len(results)}")
    print(f"通过测试数: {sum(results)}")
    print(f"失败测试数: {len(results) - sum(results)}")

    if all(results):
        print("🎉 所有测试通过！DeepBench评估系统运行正常。")
    else:
        print("❌ 部分测试失败，请检查错误信息。")

if __name__ == "__main__":
    asyncio.run(main())
