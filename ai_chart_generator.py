"""
AI驱动的学术图表生成器 - 核心框架
Author: AI Assistant
Date: 2025-09-04
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import json

class ChartType(Enum):
    """支持的图表类型"""
    LINE = "line"
    BAR = "bar"
    SCATTER = "scatter"
    HISTOGRAM = "histogram"
    HEATMAP = "heatmap"
    BOX = "box"
    VIOLIN = "violin"
    PIE = "pie"

@dataclass
class DataAnalysis:
    """数据分析结果"""
    data_types: Dict[str, str]
    numerical_columns: List[str]
    categorical_columns: List[str]
    data_shape: Tuple[int, int]
    missing_values: Dict[str, int]
    correlations: Optional[pd.DataFrame] = None

@dataclass
class ChartConfig:
    """图表配置"""
    chart_type: ChartType
    x_column: Optional[str] = None
    y_column: Optional[str] = None
    color_column: Optional[str] = None
    title: str = ""
    x_label: str = ""
    y_label: str = ""
    color_scheme: str = "viridis"
    style: str = "academic"

class DataAnalyzer:
    """数据分析器 - 智能分析数据特征"""
    
    def analyze_data(self, df: pd.DataFrame) -> DataAnalysis:
        """
        分析数据集的特征
        """
        # 处理缺失值和无效数据
        df_clean = self._clean_dataframe(df)
        
        analysis = DataAnalysis(
            data_types=df_clean.dtypes.to_dict(),
            numerical_columns=df_clean.select_dtypes(include=[np.number]).columns.tolist(),
            categorical_columns=df_clean.select_dtypes(include=['object', 'category']).columns.tolist(),
            data_shape=df_clean.shape,
            missing_values=df.isnull().sum().to_dict()
        )
        
        # 计算数值列的相关性
        if len(analysis.numerical_columns) > 1:
            analysis.correlations = df_clean[analysis.numerical_columns].corr()
        
        # 数据质量检查
        self._validate_data_quality(df_clean, analysis)
        
        return analysis
    
    def _clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """清理数据框"""
        df_clean = df.copy()
        
        # 处理空字符串和'NULL'字符串
        df_clean = df_clean.replace(['', 'NULL', 'null', 'None', 'none'], np.nan)
        
        # 尝试转换数据类型
        for col in df_clean.columns:
            # 尝试转换为数值
            try:
                df_clean[col] = pd.to_numeric(df_clean[col], errors='ignore')
            except:
                pass
                
            # 尝试转换为日期时间
            if df_clean[col].dtype == 'object':
                try:
                    df_clean[col] = pd.to_datetime(df_clean[col], errors='ignore')
                except:
                    pass
        
        return df_clean
    
    def _validate_data_quality(self, df: pd.DataFrame, analysis: DataAnalysis):
        """验证数据质量"""
        warnings = []
        
        # 检查缺失值比例
        for col, missing_count in analysis.missing_values.items():
            missing_pct = (missing_count / len(df)) * 100
            if missing_pct > 50:
                warnings.append(f"列 '{col}' 有 {missing_pct:.1f}% 的缺失值")
        
        # 检查重复行
        duplicate_rows = df.duplicated().sum()
        if duplicate_rows > 0:
            warnings.append(f"发现 {duplicate_rows} 行重复数据")
        
        # 检查数值列的异常值
        for col in analysis.numerical_columns:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            outliers = df[(df[col] < Q1 - 1.5 * IQR) | (df[col] > Q3 + 1.5 * IQR)]
            if len(outliers) > len(df) * 0.1:  # 超过10%的异常值
                warnings.append(f"列 '{col}' 可能存在较多异常值")
        
        if warnings:
            print("数据质量警告:", warnings)

class AIChartRecommender:
    """AI图表推荐器 - 基于数据特征推荐最佳图表类型"""
    
    def __init__(self):
        self.rules = self._build_recommendation_rules()
    
    def _build_recommendation_rules(self) -> Dict:
        """构建推荐规则"""
        return {
            "single_numerical": [ChartType.HISTOGRAM, ChartType.BOX],
            "two_numerical": [ChartType.SCATTER, ChartType.LINE],
            "numerical_categorical": [ChartType.BAR, ChartType.BOX, ChartType.VIOLIN],
            "multiple_numerical": [ChartType.HEATMAP, ChartType.LINE],
            "categorical_only": [ChartType.PIE, ChartType.BAR],
            "time_series": [ChartType.LINE]
        }
    
    def recommend_charts(self, analysis: DataAnalysis, 
                        primary_intent: str = "exploration") -> List[ChartType]:
        """
        基于数据分析结果推荐图表类型
        """
        recommendations = []
        
        num_numerical = len(analysis.numerical_columns)
        num_categorical = len(analysis.categorical_columns)
        
        if num_numerical == 1 and num_categorical == 0:
            recommendations.extend(self.rules["single_numerical"])
        elif num_numerical == 2 and num_categorical == 0:
            recommendations.extend(self.rules["two_numerical"])
        elif num_numerical >= 1 and num_categorical >= 1:
            recommendations.extend(self.rules["numerical_categorical"])
        elif num_numerical > 2:
            recommendations.extend(self.rules["multiple_numerical"])
        elif num_categorical > 0 and num_numerical == 0:
            recommendations.extend(self.rules["categorical_only"])
        
        return recommendations[:3]  # 返回前3个推荐

class AcademicStyleGenerator:
    """学术风格生成器 - 生成符合学术规范的图表样式"""
    
    def __init__(self):
        self.academic_styles = {
            "default": {
                "figure_size": (10, 6),
                "dpi": 300,
                "font_family": "serif",
                "font_size": 12,
                "line_width": 1.5,
                "marker_size": 6
            },
            "nature": {
                "figure_size": (8, 6),
                "font_family": "Arial",
                "color_palette": ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]
            },
            "science": {
                "figure_size": (10, 8),
                "font_family": "Helvetica",
                "color_palette": ["#0173b2", "#de8f05", "#029e73", "#cc78bc"]
            }
        }
    
    def apply_academic_style(self, style_name: str = "default"):
        """应用学术期刊样式"""
        style = self.academic_styles.get(style_name, self.academic_styles["default"])
        
        plt.rcParams.update({
            'figure.figsize': style['figure_size'],
            'font.family': style['font_family'],
            'font.size': style.get('font_size', 12),
            'lines.linewidth': style.get('line_width', 1.5),
            'lines.markersize': style.get('marker_size', 6),
            'figure.dpi': style.get('dpi', 300)
        })

class AIChartGenerator:
    """AI图表生成器 - 主要生成类"""
    
    def __init__(self):
        self.analyzer = DataAnalyzer()
        self.recommender = AIChartRecommender()
        self.style_generator = AcademicStyleGenerator()
    
    def generate_chart(self, df: pd.DataFrame, 
                      user_prompt: str = "", 
                      config: Optional[ChartConfig] = None) -> plt.Figure:
        """
        生成学术图表
        
        Args:
            df: 数据集
            user_prompt: 用户描述（如"显示销售趋势"）
            config: 可选的图表配置
        
        Returns:
            matplotlib图表对象
        """
        # 1. 分析数据
        analysis = self.analyzer.analyze_data(df)
        
        # 2. 如果没有提供配置，则自动推荐
        if config is None:
            config = self._auto_generate_config(analysis, user_prompt)
        
        # 3. 应用学术样式
        self.style_generator.apply_academic_style(config.style)
        
        # 4. 生成图表
        fig, ax = plt.subplots(figsize=(10, 6))
        
        self._render_chart(df, config, ax)
        
        # 5. 添加标题和标签
        if config.title:
            ax.set_title(config.title, fontsize=14, fontweight='bold')
        if config.x_label:
            ax.set_xlabel(config.x_label, fontsize=12)
        if config.y_label:
            ax.set_ylabel(config.y_label, fontsize=12)
        
        plt.tight_layout()
        return fig
    
    def _auto_generate_config(self, analysis: DataAnalysis, 
                            user_prompt: str) -> ChartConfig:
        """自动生成图表配置"""
        # 推荐图表类型
        recommended_types = self.recommender.recommend_charts(analysis)
        chart_type = recommended_types[0] if recommended_types else ChartType.BAR
        
        # 智能选择列
        x_col = analysis.categorical_columns[0] if analysis.categorical_columns else None
        y_col = analysis.numerical_columns[0] if analysis.numerical_columns else None
        
        # 生成标题
        title = self._generate_title(user_prompt, chart_type, x_col, y_col)
        
        return ChartConfig(
            chart_type=chart_type,
            x_column=x_col,
            y_column=y_col,
            title=title,
            x_label=x_col or "X轴",
            y_label=y_col or "Y轴"
        )
    
    def _generate_title(self, user_prompt: str, chart_type: ChartType, 
                       x_col: str, y_col: str) -> str:
        """生成图表标题"""
        if user_prompt:
            return user_prompt
        
        type_names = {
            ChartType.LINE: "趋势图",
            ChartType.BAR: "柱状图",
            ChartType.SCATTER: "散点图",
            ChartType.HISTOGRAM: "直方图",
            ChartType.HEATMAP: "热力图"
        }
        
        chart_name = type_names.get(chart_type, "图表")
        if x_col and y_col:
            return f"{y_col}与{x_col}的关系{chart_name}"
        elif y_col:
            return f"{y_col}的{chart_name}"
        else:
            return f"数据{chart_name}"
    
    def _render_chart(self, df: pd.DataFrame, config: ChartConfig, ax):
        """渲染具体图表"""
        if config.chart_type == ChartType.LINE:
            self._render_line_chart(df, config, ax)
        elif config.chart_type == ChartType.BAR:
            self._render_bar_chart(df, config, ax)
        elif config.chart_type == ChartType.SCATTER:
            self._render_scatter_chart(df, config, ax)
        elif config.chart_type == ChartType.HISTOGRAM:
            self._render_histogram(df, config, ax)
        elif config.chart_type == ChartType.HEATMAP:
            self._render_heatmap(df, config, ax)
    
    def _render_line_chart(self, df: pd.DataFrame, config: ChartConfig, ax):
        """渲染线图"""
        if config.x_column and config.y_column:
            ax.plot(df[config.x_column], df[config.y_column], 
                   marker='o', linewidth=2, markersize=4)
    
    def _render_bar_chart(self, df: pd.DataFrame, config: ChartConfig, ax):
        """渲染柱状图"""
        if config.x_column and config.y_column:
            ax.bar(df[config.x_column], df[config.y_column])
    
    def _render_scatter_chart(self, df: pd.DataFrame, config: ChartConfig, ax):
        """渲染散点图"""
        if config.x_column and config.y_column:
            scatter = ax.scatter(df[config.x_column], df[config.y_column], 
                               alpha=0.7, s=50)
    
    def _render_histogram(self, df: pd.DataFrame, config: ChartConfig, ax):
        """渲染直方图"""
        if config.y_column:
            ax.hist(df[config.y_column], bins=20, alpha=0.7, edgecolor='black')
    
    def _render_heatmap(self, df: pd.DataFrame, config: ChartConfig, ax):
        """渲染热力图"""
        numerical_df = df.select_dtypes(include=[np.number])
        if not numerical_df.empty:
            corr_matrix = numerical_df.corr()
            sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', 
                       center=0, ax=ax, fmt='.2f')

# 使用示例和测试代码
if __name__ == "__main__":
    # 创建示例数据
    np.random.seed(42)
    sample_data = pd.DataFrame({
        '年份': range(2015, 2025),
        '销售额': np.random.randint(100, 1000, 10),
        '利润': np.random.randint(10, 100, 10),
        '地区': ['北区', '南区', '东区', '西区', '中区'] * 2
    })
    
    # 初始化生成器
    generator = AIChartGenerator()
    
    # 生成图表
    fig = generator.generate_chart(sample_data, "销售额趋势分析")
    
    # 保存图表
    fig.savefig('academic_chart_example.png', dpi=300, bbox_inches='tight')
    print("学术图表已生成并保存为 academic_chart_example.png")
    
    # 显示数据分析结果
    analysis = generator.analyzer.analyze_data(sample_data)
    print(f"\n数据分析结果:")
    print(f"数据形状: {analysis.data_shape}")
    print(f"数值列: {analysis.numerical_columns}")
    print(f"分类列: {analysis.categorical_columns}")
    
    # 显示推荐的图表类型
    recommendations = generator.recommender.recommend_charts(analysis)
    print(f"推荐的图表类型: {[r.value for r in recommendations]}")