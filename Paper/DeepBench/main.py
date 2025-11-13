"""
DeepBench评估系统主服务
基于RACE和FACT框架的学术内容评估平台
"""

import os
import asyncio
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn

from models.evaluation import (
    EvaluationInput, EvaluationResult, EvaluationSession, EvaluationType, EvaluationStatus,
    RACEScore, FACTScore
)
from evaluators.race_evaluators import RACEEvaluator
from evaluators.fact_evaluators import FACTEvaluator

app = FastAPI(
    title="DeepBench评估系统",
    description="基于RACE和FACT框架的学术内容评估平台",
    version="1.0.0"
)

# 全局状态管理
evaluation_sessions: Dict[str, EvaluationSession] = {}
active_evaluations: Dict[str, EvaluationResult] = {}

class EvaluationRequest(BaseModel):
    """评估请求"""
    content: str
    content_type: str = "paper"  # paper, report, analysis
    evaluation_type: EvaluationType = EvaluationType.COMBINED
    task_requirements: Optional[List[str]] = None
    reference_urls: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None

class EvaluationResponse(BaseModel):
    """评估响应"""
    evaluation_id: str
    session_id: str
    status: EvaluationStatus
    message: str

@app.post("/evaluate/race", response_model=EvaluationResponse)
async def evaluate_race(request: EvaluationRequest, background_tasks: BackgroundTasks):
    """执行RACE评估"""
    evaluation_id = str(uuid.uuid4())
    session_id = f"session_{len(evaluation_sessions)}"

    # 创建评估会话
    if session_id not in evaluation_sessions:
        evaluation_sessions[session_id] = EvaluationSession(
            session_id=session_id,
            created_at=datetime.now()
        )

    # 创建评估输入
    evaluation_input = EvaluationInput(
        content=request.content,
        content_type=request.content_type,
        evaluation_type=EvaluationType.RACE,
        task_requirements=request.task_requirements,
        reference_urls=request.reference_urls,
        metadata=request.metadata
    )

    # 创建评估结果对象
    evaluation_result = EvaluationResult(
        evaluation_id=evaluation_id,
        input_data=evaluation_input,
        status=EvaluationStatus.PENDING,
        created_at=datetime.now()
    )

    # 添加到活跃评估和会话
    active_evaluations[evaluation_id] = evaluation_result
    evaluation_sessions[session_id].evaluations.append(evaluation_result)

    # 启动后台评估任务
    background_tasks.add_task(run_race_evaluation, evaluation_id)

    return EvaluationResponse(
        evaluation_id=evaluation_id,
        session_id=session_id,
        status=EvaluationStatus.PENDING,
        message="RACE评估任务已启动"
    )

@app.post("/evaluate/fact", response_model=EvaluationResponse)
async def evaluate_fact(request: EvaluationRequest, background_tasks: BackgroundTasks):
    """执行FACT评估"""
    evaluation_id = str(uuid.uuid4())
    session_id = f"session_{len(evaluation_sessions)}"

    # 创建评估会话
    if session_id not in evaluation_sessions:
        evaluation_sessions[session_id] = EvaluationSession(
            session_id=session_id,
            created_at=datetime.now()
        )

    # 创建评估输入
    evaluation_input = EvaluationInput(
        content=request.content,
        content_type=request.content_type,
        evaluation_type=EvaluationType.FACT,
        task_requirements=request.task_requirements,
        reference_urls=request.reference_urls,
        metadata=request.metadata
    )

    # 创建评估结果对象
    evaluation_result = EvaluationResult(
        evaluation_id=evaluation_id,
        input_data=evaluation_input,
        status=EvaluationStatus.PENDING,
        created_at=datetime.now()
    )

    # 添加到活跃评估和会话
    active_evaluations[evaluation_id] = evaluation_result
    evaluation_sessions[session_id].evaluations.append(evaluation_result)

    # 启动后台评估任务
    background_tasks.add_task(run_fact_evaluation, evaluation_id)

    return EvaluationResponse(
        evaluation_id=evaluation_id,
        session_id=session_id,
        status=EvaluationStatus.PENDING,
        message="FACT评估任务已启动"
    )

@app.post("/evaluate/combined", response_model=EvaluationResponse)
async def evaluate_combined(request: EvaluationRequest, background_tasks: BackgroundTasks):
    """执行组合评估（RACE + FACT）"""
    evaluation_id = str(uuid.uuid4())
    session_id = f"session_{len(evaluation_sessions)}"

    # 创建评估会话
    if session_id not in evaluation_sessions:
        evaluation_sessions[session_id] = EvaluationSession(
            session_id=session_id,
            created_at=datetime.now()
        )

    # 创建评估输入
    evaluation_input = EvaluationInput(
        content=request.content,
        content_type=request.content_type,
        evaluation_type=EvaluationType.COMBINED,
        task_requirements=request.task_requirements,
        reference_urls=request.reference_urls,
        metadata=request.metadata
    )

    # 创建评估结果对象
    evaluation_result = EvaluationResult(
        evaluation_id=evaluation_id,
        input_data=evaluation_input,
        status=EvaluationStatus.PENDING,
        created_at=datetime.now()
    )

    # 添加到活跃评估和会话
    active_evaluations[evaluation_id] = evaluation_result
    evaluation_sessions[session_id].evaluations.append(evaluation_result)

    # 启动后台评估任务
    background_tasks.add_task(run_combined_evaluation, evaluation_id)

    return EvaluationResponse(
        evaluation_id=evaluation_id,
        session_id=session_id,
        status=EvaluationStatus.PENDING,
        message="组合评估任务已启动"
    )

@app.get("/evaluation/{evaluation_id}")
async def get_evaluation_result(evaluation_id: str):
    """获取评估结果"""
    if evaluation_id not in active_evaluations:
        raise HTTPException(status_code=404, detail="评估任务不存在")

    evaluation_result = active_evaluations[evaluation_id]

    # 如果评估完成，返回完整结果
    if evaluation_result.status == EvaluationStatus.COMPLETED:
        return evaluation_result.dict()
    # 如果评估失败，返回错误信息
    elif evaluation_result.status == EvaluationStatus.FAILED:
        return {
            "evaluation_id": evaluation_id,
            "status": evaluation_result.status,
            "error_message": evaluation_result.error_message,
            "processing_time": evaluation_result.processing_time
        }
    # 如果仍在进行中，返回状态信息
    else:
        return {
            "evaluation_id": evaluation_id,
            "status": evaluation_result.status,
            "message": "评估任务进行中"
        }

@app.get("/session/{session_id}")
async def get_session_evaluations(session_id: str):
    """获取会话中的所有评估"""
    if session_id not in evaluation_sessions:
        raise HTTPException(status_code=404, detail="会话不存在")

    session = evaluation_sessions[session_id]
    return session.dict()

@app.delete("/evaluation/{evaluation_id}")
async def delete_evaluation(evaluation_id: str):
    """删除评估结果"""
    if evaluation_id in active_evaluations:
        del active_evaluations[evaluation_id]
        return {"message": "评估结果已删除"}
    else:
        raise HTTPException(status_code=404, detail="评估任务不存在")

@app.delete("/session/{session_id}")
async def delete_session(session_id: str):
    """删除会话"""
    if session_id in evaluation_sessions:
        # 删除会话中的所有评估
        session = evaluation_sessions[session_id]
        for evaluation in session.evaluations:
            if evaluation.evaluation_id in active_evaluations:
                del active_evaluations[evaluation.evaluation_id]

        del evaluation_sessions[session_id]
        return {"message": "会话已删除"}
    else:
        raise HTTPException(status_code=404, detail="会话不存在")

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "active_evaluations": len(active_evaluations),
        "active_sessions": len(evaluation_sessions)
    }

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "DeepBench评估系统",
        "version": "1.0.0",
        "endpoints": {
            "RACE评估": "POST /evaluate/race",
            "FACT评估": "POST /evaluate/fact",
            "组合评估": "POST /evaluate/combined",
            "获取结果": "GET /evaluation/{evaluation_id}",
            "获取会话": "GET /session/{session_id}",
            "健康检查": "GET /health"
        }
    }

# 后台评估任务

async def run_race_evaluation(evaluation_id: str):
    """运行RACE评估"""
    try:
        evaluation_result = active_evaluations[evaluation_id]
        evaluation_result.status = EvaluationStatus.RUNNING

        start_time = datetime.now()

        # 初始化RACE评估器
        race_evaluator = RACEEvaluator()

        # 执行评估
        race_score = await race_evaluator.evaluate(evaluation_result.input_data)

        # 更新结果
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()

        evaluation_result.race_score = race_score
        evaluation_result.status = EvaluationStatus.COMPLETED
        evaluation_result.completed_at = end_time
        evaluation_result.processing_time = processing_time

        print(f"RACE评估完成: {evaluation_id}")

    except Exception as e:
        evaluation_result.status = EvaluationStatus.FAILED
        evaluation_result.error_message = str(e)
        evaluation_result.completed_at = datetime.now()
        print(f"RACE评估失败: {evaluation_id} - {str(e)}")

async def run_fact_evaluation(evaluation_id: str):
    """运行FACT评估"""
    try:
        evaluation_result = active_evaluations[evaluation_id]
        evaluation_result.status = EvaluationStatus.RUNNING

        start_time = datetime.now()

        # 初始化FACT评估器
        fact_evaluator = FACTEvaluator()

        # 执行评估
        fact_score = await fact_evaluator.evaluate(evaluation_result.input_data)

        # 更新结果
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()

        evaluation_result.fact_score = fact_score
        evaluation_result.status = EvaluationStatus.COMPLETED
        evaluation_result.completed_at = end_time
        evaluation_result.processing_time = processing_time

        print(f"FACT评估完成: {evaluation_id}")

    except Exception as e:
        evaluation_result.status = EvaluationStatus.FAILED
        evaluation_result.error_message = str(e)
        evaluation_result.completed_at = datetime.now()
        print(f"FACT评估失败: {evaluation_id} - {str(e)}")

async def run_combined_evaluation(evaluation_id: str):
    """运行组合评估"""
    try:
        evaluation_result = active_evaluations[evaluation_id]
        evaluation_result.status = EvaluationStatus.RUNNING

        start_time = datetime.now()

        # 并行执行RACE和FACT评估
        race_evaluator = RACEEvaluator()
        fact_evaluator = FACTEvaluator()

        race_task = race_evaluator.evaluate(evaluation_result.input_data)
        fact_task = fact_evaluator.evaluate(evaluation_result.input_data)

        race_score, fact_score = await asyncio.gather(race_task, fact_task)

        # 计算组合得分
        combined_score = (race_score.overall_score + fact_score.overall_score) / 2

        # 更新结果
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()

        evaluation_result.race_score = race_score
        evaluation_result.fact_score = fact_score
        evaluation_result.combined_score = round(combined_score, 2)
        evaluation_result.status = EvaluationStatus.COMPLETED
        evaluation_result.completed_at = end_time
        evaluation_result.processing_time = processing_time

        print(f"组合评估完成: {evaluation_id}")

    except Exception as e:
        evaluation_result.status = EvaluationStatus.FAILED
        evaluation_result.error_message = str(e)
        evaluation_result.completed_at = datetime.now()
        print(f"组合评估失败: {evaluation_id} - {str(e)}")

if __name__ == "__main__":
    # 检查API密钥
    gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not gemini_key:
        print("警告: 未设置GEMINI_API_KEY或GOOGLE_API_KEY环境变量")
        print("请设置环境变量: set GOOGLE_API_KEY='your-google-api-key'")

    print("启动DeepBench评估系统...")
    print("访问 http://localhost:8001 查看API文档")
    uvicorn.run(app, host="0.0.0.0", port=8001)
