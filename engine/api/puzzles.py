"""
谜题 API 路由 — /api/puzzles/*

生成谜题实例、管理模板库。
"""

import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from models import (
    PuzzleTemplate, PuzzleInstance,
    GenerateRequest, GenerateResponse,
    TemplateListResponse, PromoteRequest,
    PuzzleType, Difficulty,
)
from generator import load_templates, save_template, generate_puzzle

router = APIRouter(prefix="/api/puzzles", tags=["puzzles"])


# ═══════════════════════════════════════════════════════════════════
# 模板管理
# ═══════════════════════════════════════════════════════════════════

@router.get("/templates", response_model=TemplateListResponse)
async def list_templates(
    type: Optional[str] = Query(None, description="按类型筛选"),
    verified_only: bool = Query(False, description="仅显示已验证模板"),
):
    """列出所有可用谜题模板。"""
    templates = load_templates()

    if type:
        try:
            pt = PuzzleType(type)
            templates = [t for t in templates if t.type == pt]
        except ValueError:
            raise HTTPException(status_code=400, detail=f"未知谜题类型: {type}")

    if verified_only:
        templates = [t for t in templates if t.lifecycle.verified]

    # 按已验证优先排序
    templates.sort(key=lambda t: (not t.lifecycle.verified, t.id))

    return TemplateListResponse(
        templates=templates,
        total=len(templates),
    )


@router.get("/templates/{template_id}", response_model=PuzzleTemplate)
async def get_template(template_id: str):
    """获取单个模板详情。"""
    templates = load_templates()
    for t in templates:
        if t.id == template_id:
            return t
    raise HTTPException(status_code=404, detail=f"模板未找到: {template_id}")


# ═══════════════════════════════════════════════════════════════════
# 谜题生成
# ═══════════════════════════════════════════════════════════════════

@router.post("/generate", response_model=GenerateResponse)
async def generate(request: GenerateRequest):
    """
    生成谜题实例。

    优先级：已验证模板 > 未验证模板 > 从零生成。
    模板中的占位符（{deity}、{holy_symbol} 等）将根据 theme_hint 填入。
    """
    instance, notes = generate_puzzle(request)
    return GenerateResponse(
        instance=instance,
        generated_at=datetime.now(timezone.utc).isoformat(),
        notes=notes,
    )


# ═══════════════════════════════════════════════════════════════════
# 模板晋升
# ═══════════════════════════════════════════════════════════════════

@router.post("/templates/promote", response_model=PuzzleTemplate)
async def promote_to_template(request: PromoteRequest):
    """
    将一个已验证的谜题实例晋升为模板。

    这会在模板库中创建新条目，供后续生成使用。
    """
    # TODO: 从实例存储中加载实例数据
    # 目前占位——等实例持久化机制就绪后实现
    raise HTTPException(status_code=501, detail="晋升功能将在实例持久化后实现")


# ═══════════════════════════════════════════════════════════════════
# 类型与难度枚举
# ═══════════════════════════════════════════════════════════════════

@router.get("/types")
async def list_types():
    """返回所有可用的谜题类型及其描述。"""
    return {
        "types": [
            {"type": "lore_slab",        "name": "圣物石板",   "families": ["lore", "item"],
             "desc": "理解故事/传说 → 选择正确物品放入凹槽"},
            {"type": "multi_key",        "name": "多钥之锁",   "families": ["item", "mechanism"],
             "desc": "收集钥匙 → 找出正确的钥匙和插入顺序"},
            {"type": "chain_mechanism",  "name": "连锁机关",   "families": ["mechanism", "coop"],
             "desc": "分阶段触发连锁机关，可能需要多人配合"},
            {"type": "riddle_lock",      "name": "谜语之锁",   "families": ["riddle", "item"],
             "desc": "解谜语 → 答案指向特定物品/位置/行动"},
            {"type": "rune_sequence",    "name": "符文序列",   "families": ["pattern"],
             "desc": "观察线索 → 按正确顺序激活符文/符号"},
            {"type": "lever_logic",      "name": "拉杆逻辑",   "families": ["mechanism", "pattern"],
             "desc": "多个拉杆/开关 → 满足逻辑条件组"},
            {"type": "coop_hold",        "name": "协作按压",   "families": ["coop", "mechanism"],
             "desc": "需要 X 人同时站在特定位置/按住某物"},
            {"type": "symbol_match",     "name": "符号匹配",   "families": ["pattern", "lore"],
             "desc": "观察环境中的符号 → 在面板上重现"},
            {"type": "false_lead",       "name": "识破谎言",   "families": ["lore", "riddle"],
             "desc": "多个线索中只有一个是真的——识破谎言"},
        ]
    }
