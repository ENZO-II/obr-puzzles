"""
露克蕾西娅 · 谜题引擎 — 生成器

从模板参数化生成谜题实例。核心逻辑：
1. 接收 PuzzleType + Difficulty + 叙事种子
2. 匹配合适模板 → 填入具体值 → 生成答案
3. 如果无匹配模板，从零生成（标记为 generated，需 DM 验证）
"""

import hashlib
import json
import random
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from models import (
    PuzzleTemplate, PuzzleInstance, PuzzleType, Difficulty,
    GenerateRequest, PuzzleSlot, DIFFICULTY_DC_MAP, DIFFICULTY_PARAMS_MAP,
)

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"

# ═══════════════════════════════════════════════════════════════════
# 占位符知识库 — 根据 theme_hint 提供填充数据
# ═══════════════════════════════════════════════════════════════════

DEITY_KNOWLEDGE = {
    "塞伦涅": {
        "holy_symbol": "一轮新月与七颗星",
        "accent_color": "银白",
        "correct_items": ["银月徽记", "星光徽记", "旅者之杖"],
        "domain": "月光、猎手、引渡亡魂",
    },
    "苏伦": {
        "holy_symbol": "一轮新月与七颗星",
        "accent_color": "银白",
        "correct_items": ["银月徽记", "星光徽记", "旅者之杖"],
        "domain": "月光、猎手、引渡亡魂",
    },
    "密斯特拉": {
        "holy_symbol": "七颗蓝色星辰围成的圆环",
        "accent_color": "湛蓝",
        "correct_items": ["星辰碎片", "魔法之书", "蓝宝石之眼"],
        "domain": "魔法、知识、奥秘",
    },
    "坦帕斯": {
        "holy_symbol": "一柄染血的战斧",
        "accent_color": "暗红",
        "correct_items": ["战斧徽记", "断剑残片", "狼牙护符"],
        "domain": "战争、勇气、力量",
    },
    "洛山达": {
        "holy_symbol": "初升的朝阳",
        "accent_color": "金橙",
        "correct_items": ["旭日徽记", "金色玫瑰", "黎明之钟"],
        "domain": "黎明、新生、希望",
    },
}

DEFAULT_KNOWLEDGE = {
    "holy_symbol": "不可名状的古老印记",
    "accent_color": "幽暗",
    "correct_items": ["银月徽记", "星光徽记", "旅者之杖"],
    "domain": "未知、神秘、远古",
}

# ═══════════════════════════════════════════════════════════════════
# 符文知识库
# ═══════════════════════════════════════════════════════════════════

RUNE_POOL = [
    # 经典四元素 —— 炼金术基础
    {"id": "rune_fire",    "name": "焰之符文",  "element": "火", "desc": "边缘跳动着火焰的纹路", "shape": "向上的三角形"},
    {"id": "rune_water",   "name": "涟之符文",  "element": "水", "desc": "如水波般蜿蜒的曲线",   "shape": "三道水平波纹"},
    {"id": "rune_wind",    "name": "岚之符文",  "element": "风", "desc": "轻盈飘逸的螺旋纹",     "shape": "逆时针漩涡"},
    {"id": "rune_earth",   "name": "岩之符文",  "element": "土", "desc": "方正厚重的几何图案",     "shape": "层叠的正方形"},
    # 扩展元素 —— 高难度时加入
    {"id": "rune_light",   "name": "光之符文",  "element": "光", "desc": "闪耀着星芒的十字纹",     "shape": "十字放射线"},
    {"id": "rune_shadow",  "name": "影之符文",  "element": "暗", "desc": "深不见底的墨黑纹路",     "shape": "内凹的椭圆"},
    {"id": "rune_life",    "name": "生之符文",  "element": "生命","desc": "如藤蔓般延伸的绿纹",     "shape": "分叉的藤蔓"},
    {"id": "rune_death",   "name": "死之符文",  "element": "死亡","desc": "冰冷锐利的苍白刻痕",     "shape": "倒置的三角"},
]

# 经典四元素索引
CLASSIC_RUNE_INDICES = list(range(4))

LOCATION_POOL = [
    "石壁", "神殿大门", "古代陵墓", "法师塔", "精灵遗迹",
    "矮人锻炉", "龙穴", "深渊裂隙", "天空祭坛", "地底圣殿",
]

CLUE_TEXTS = [
    "先有光与热，水从虚空凝聚，风与水共舞，大地自混沌沉降",
    "火焰燃起时，流水开始吟唱，风吹过水面，石头沉入寂静",
    "太阳升起，雨水落下，风带来种子，土地孕育生命",
    "锻造需要火焰，淬火需要流水，冷却需要清风，成品归于大地",
]


def _get_rune_knowledge(theme_hint: str) -> dict:
    """根据 theme_hint 获取符文主题数据。"""
    import random as _rnd
    location = theme_hint if theme_hint else _rnd.choice(LOCATION_POOL)
    clue = _rnd.choice(CLUE_TEXTS)
    return {
        "location": location,
        "clue_text": clue,
        "accent_color": _rnd.choice(["蔚蓝", "翠绿", "金橙", "紫罗兰", "苍白"]),
    }


# ═══════════════════════════════════════════════════════════════════
# 符文序列生成
# ═══════════════════════════════════════════════════════════════════

def _generate_rune_solutions(slots: list, difficulty: str) -> list:
    """
    为符文序列谜题生成答案：从符文池中选取 → 洗牌成序列 → 分配到槽位。

    easy/medium: 仅使用经典四元素（火水风土），提示准确
    hard/deadly: 加入扩展元素（光暗生死），提示更抽象
    """
    rune_count = len(slots)
    if difficulty == "easy":
        rune_count = min(rune_count, 3)
        source_pool = [RUNE_POOL[i] for i in CLASSIC_RUNE_INDICES]
    elif difficulty == "hard":
        rune_count = min(rune_count, 6)
        source_pool = RUNE_POOL  # 全部8个
    elif difficulty == "deadly":
        rune_count = min(rune_count, 8)
        source_pool = RUNE_POOL
    else:  # medium
        rune_count = min(rune_count, 4)
        source_pool = [RUNE_POOL[i] for i in CLASSIC_RUNE_INDICES]

    # 选取符文并洗牌
    pool = random.sample(source_pool, min(rune_count, len(source_pool)))
    random.shuffle(pool)

    rune_names = [r["name"] for r in pool]
    rune_list_str = "、".join(rune_names)

    filled_slots = []
    for i, slot in enumerate(slots[:rune_count]):
        slot = dict(slot)
        if i < len(pool):
            slot["solution"] = {
                "rune_id": pool[i]["id"],
                "rune_name": pool[i]["name"],
                "element": pool[i]["element"],
                "shape": pool[i]["shape"],
            }
        filled_slots.append(slot)

    # 返回额外元数据供占位符使用
    meta = {
        "rune_count": rune_count,
        "rune_list": rune_list_str,
        "rune_1_name": pool[0]["name"] if len(pool) > 0 else "?",
        "rune_2_name": pool[1]["name"] if len(pool) > 1 else "?",
        "rune_3_name": pool[2]["name"] if len(pool) > 2 else "?",
        "rune_4_name": pool[3]["name"] if len(pool) > 3 else "?",
    }
    return filled_slots, meta


# ═══════════════════════════════════════════════════════════════════
# 拉杆逻辑生成
# ═══════════════════════════════════════════════════════════════════

LEVER_CLUE_TEXTS = [
    "上与下之间——藏着锻造的秘密",
    "举锤者为上，垂手者为下——矮人工匠的古老暗号",
    "奇数向上则门开，偶数向下则锁固",
    "一上一下，再上再下——就像锻打的节拍",
]


def _generate_lever_solutions(slots: list, difficulty: str) -> list:
    """
    为拉杆逻辑谜题生成答案：每根拉杆随机分配上/下位置。
    """
    lever_count = len(slots)
    if difficulty == "easy":
        lever_count = min(lever_count, 3)
    elif difficulty == "hard":
        lever_count = min(lever_count, 6)
    elif difficulty == "deadly":
        lever_count = min(lever_count, 8)

    # 为每根拉杆随机选择位置
    positions = [random.choice(["up", "down"]) for _ in range(lever_count)]
    up_count = sum(1 for p in positions if p == "up")

    filled_slots = []
    for i, slot in enumerate(slots[:lever_count]):
        slot = dict(slot)
        pos = positions[i]
        slot["solution"] = {
            "position": pos,
            "label": "↑ 上" if pos == "up" else "↓ 下",
        }
        filled_slots.append(slot)

    # 提示用变量
    up_indices = [i + 1 for i, p in enumerate(positions) if p == "up"]
    revealed_indices = random.sample(range(len(positions)), min(3, len(positions)))

    meta = {
        "lever_count": lever_count,
        "clue_text": random.choice(LEVER_CLUE_TEXTS),
        "correct_up_count": up_count,
        "correct_count_hint": str(lever_count - random.randint(0, 1)),
        "lever_1_pos": "↑" if positions[0] == "up" else "↓" if len(positions) > 0 else "?",
        "lever_3_pos": "↑" if len(positions) > 2 and positions[2] == "up" else "↓" if len(positions) > 2 else "?",
        "lever_4_pos": "↑" if len(positions) > 3 and positions[3] == "up" else "↓" if len(positions) > 3 else "?",
    }
    return filled_slots, meta


def _get_deity_knowledge(theme_hint: str) -> dict:
    """根据 theme_hint 匹配知识库，返回填充数据。"""
    if not theme_hint:
        return DEFAULT_KNOWLEDGE
    for name, data in DEITY_KNOWLEDGE.items():
        if name in theme_hint:
            return data
    return DEFAULT_KNOWLEDGE


# ═══════════════════════════════════════════════════════════════════
# 占位符替换
# ═══════════════════════════════════════════════════════════════════

def _fill_placeholders(text: str, vars_dict: dict) -> str:
    """替换文本中的 {key} 占位符。"""
    for key, value in vars_dict.items():
        text = text.replace(f"{{{key}}}", str(value))
    return text


def _fill_all_placeholders(instance_data: dict, theme_hint: str, extra_vars: dict = None) -> dict:
    """
    递归替换实例数据中所有字符串的占位符。
    根据 theme_hint 从知识库获取填充数据，合并 extra_vars。
    """
    knowledge = _get_deity_knowledge(theme_hint)
    rune_knowledge = _get_rune_knowledge(theme_hint)
    item_pool = instance_data.get("item_pool", [])
    correct_items = [i for i in item_pool if i.get("correct_for")]

    vars_dict = {
        "deity": theme_hint or "未知神祇",
        "holy_symbol": knowledge["holy_symbol"],
        "accent_color": knowledge.get("accent_color", rune_knowledge["accent_color"]),
        "location": rune_knowledge["location"],
        "clue_text": rune_knowledge["clue_text"],
        "pool_size": len(item_pool),
        "correct_item_1": correct_items[0]["label"] if len(correct_items) > 0 else "???",
        "correct_item_2": correct_items[1]["label"] if len(correct_items) > 1 else "???",
        "correct_item_3": correct_items[2]["label"] if len(correct_items) > 2 else "???",
        "trap_bait_label": next((i["label"] for i in item_pool if i.get("is_trap_bait")), "???"),
    }

    # 合并符文/其他类型的额外变量
    if extra_vars:
        vars_dict.update(extra_vars)

    def _recurse(obj):
        if isinstance(obj, str):
            return _fill_placeholders(obj, vars_dict)
        elif isinstance(obj, dict):
            return {k: _recurse(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [_recurse(v) for v in obj]
        return obj

    return _recurse(instance_data)


# ═══════════════════════════════════════════════════════════════════
# 答案生成
# ═══════════════════════════════════════════════════════════════════

def _generate_slot_solutions(slots: list, item_pool: list) -> list:
    """
    根据 item_pool 的 correct_for 字段为每个 slot 填入 solution。
    solution 格式: {"item_id": "token_1", "item_label": "银月徽记"}
    """
    # 建立 correct_for → item 的映射
    correct_map = {}
    for item in item_pool:
        if item.get("correct_for"):
            correct_map[item["correct_for"]] = item

    filled_slots = []
    for slot in slots:
        slot = dict(slot)  # shallow copy
        correct_item = correct_map.get(slot["id"])
        if correct_item:
            slot["solution"] = {
                "item_id": correct_item["id"],
                "item_label": correct_item["label"],
            }
        filled_slots.append(slot)
    return filled_slots


# ═══════════════════════════════════════════════════════════════════
# 模板加载
# ═══════════════════════════════════════════════════════════════════

def load_templates() -> list[PuzzleTemplate]:
    """从 templates/ 目录加载所有模板。"""
    templates = []
    if not TEMPLATES_DIR.exists():
        return templates
    for f in sorted(TEMPLATES_DIR.glob("*.json")):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            templates.append(PuzzleTemplate(**data))
        except Exception as e:
            import logging
            logging.getLogger("puzzle-engine").warning(f"模板 {f.name} 加载失败: {e}")
    return templates


def save_template(tpl: PuzzleTemplate) -> Path:
    """保存模板到文件。"""
    TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
    fpath = TEMPLATES_DIR / f"{tpl.id}.json"
    fpath.write_text(tpl.model_dump_json(indent=2, by_alias=False), encoding="utf-8")
    return fpath


# ═══════════════════════════════════════════════════════════════════
# 谜题生成
# ═══════════════════════════════════════════════════════════════════

def generate_puzzle(request: GenerateRequest) -> tuple[PuzzleInstance, str]:
    """
    谜题生成主入口。

    优先级：
    1. 匹配已验证模板 → 参数化填入
    2. 匹配未验证模板 → 参数化填入（标注需验证）
    3. 无模板 → 从零生成（标注需验证）

    返回 (instance, notes)。
    """
    all_templates = load_templates()

    # 按匹配优先级排序：同类型 + 同难度 > 同类型 > 无匹配
    verified = [t for t in all_templates if t.type == request.type
                and t.difficulty == request.difficulty
                and t.lifecycle.verified]
    unverified = [t for t in all_templates if t.type == request.type
                  and t.difficulty == request.difficulty
                  and not t.lifecycle.verified]

    # 选择最佳模板
    chosen = None
    notes = ""
    if verified:
        chosen = verified[0]
        notes = f"基于已验证模板 {chosen.id}"
    elif unverified:
        chosen = unverified[0]
        notes = f"基于未验证模板 {chosen.id} — 建议 DM 验证后使用"

    if chosen:
        instance = _instantiate_template(chosen, request)
    else:
        instance = _generate_from_scratch(request)
        notes = "从零生成 — 必须 DM 验证后再使用"

    # 计算答案哈希
    instance.solution_hash = _hash_solution(instance.slots)
    instance.created_at = datetime.now(timezone.utc).isoformat()

    return instance, notes


def _instantiate_template(tpl: PuzzleTemplate, request: GenerateRequest) -> PuzzleInstance:
    """将模板参数化填入具体值——替换占位符、生成答案、洗牌物品池。"""
    theme_hint = request.theme_hint or ""

    # 按类型选择答案生成策略
    if tpl.type.value == "rune_sequence":
        slots_raw = [slot.model_dump() for slot in tpl.slots]
        slots_filled, extra_vars = _generate_rune_solutions(slots_raw, request.difficulty.value)
        item_pool_raw = []
    elif tpl.type.value == "lever_logic":
        slots_raw = [slot.model_dump() for slot in tpl.slots]
        slots_filled, extra_vars = _generate_lever_solutions(slots_raw, request.difficulty.value)
        item_pool_raw = []
    else:
        # 默认：lore_slab / lever_logic 等插槽 + 物品池类型
        item_pool_raw = [item.model_dump() for item in tpl.item_pool]
        random.shuffle(item_pool_raw)
        slots_raw = [slot.model_dump() for slot in tpl.slots]
        slots_filled = _generate_slot_solutions(slots_raw, item_pool_raw)
        extra_vars = {}

    # 更新生命周期
    lifecycle = tpl.lifecycle.model_copy()
    lifecycle.usage_count += 1

    # DC 覆盖
    dc = request.dc if request.dc is not None else tpl.dc

    # 构建初始实例数据（JSON → 占位符替换 → Pydantic）
    raw = {
        "id": f"puzzle-{uuid.uuid4().hex[:8]}",
        "template_id": tpl.id,
        "template_version": tpl.lifecycle.version,
        "type": tpl.type.value,
        "families": [f.value for f in tpl.families],
        "difficulty": request.difficulty.value,
        "dc": dc,
        "theme": {
            "flavor_name": tpl.theme.flavor_name,
            "description": tpl.theme.description,
            "ambient": tpl.theme.ambient,
            "difficulty_hint": tpl.theme.difficulty_hint,
        },
        "narrative": {
            "setup": tpl.narrative.setup,
            "twist": tpl.narrative.twist,
            "reward_discovery": tpl.narrative.reward_discovery,
        },
        "skill_checks": [sc.model_dump() for sc in tpl.skill_checks],
        "slots": slots_filled,
        "item_pool": item_pool_raw,
        "hints": [h.model_dump() for h in tpl.hints],
        "coop": tpl.coop.model_dump(),
        "on_success": tpl.on_success.model_dump(),
        "on_failure": tpl.on_failure.model_dump(),
        "partial_progress": tpl.partial_progress,
        "tags": tpl.tags,
    }

    # 占位符替换（合并符文元数据）
    raw = _fill_all_placeholders(raw, theme_hint, extra_vars)

    # 拼接叙事种子
    if request.narrative_seed:
        raw["narrative"]["setup"] = request.narrative_seed + "\n\n" + raw["narrative"]["setup"]

    return PuzzleInstance(**raw)


def _generate_from_scratch(request: GenerateRequest) -> PuzzleInstance:
    """从零生成谜题（无模板匹配时）。"""
    dc_range = DIFFICULTY_DC_MAP.get(request.difficulty, (11, 16))
    dc = request.dc if request.dc is not None else dc_range[0]

    import uuid as _uuid

    return PuzzleInstance(
        id=f"puzzle-{_uuid.uuid4().hex[:8]}",
        template_id="",
        type=request.type,
        difficulty=request.difficulty,
        dc=dc,
        theme={
            "flavor_name": request.theme_hint or "未知谜题",
            "description": request.narrative_seed or "一个等待被解开的谜题……",
        },
        narrative={"setup": request.narrative_seed or ""},
        slots=[],
        item_pool=[],
        hints=[],
        coop={},
        on_success={"message": "谜题被解开了！"},
        on_failure={},
    )


def _hash_solution(slots: list) -> str:
    """对答案做 SHA256 哈希，客户端比对用。"""
    parts = []
    for slot in slots:
        if slot.solution:
            parts.append(json.dumps(slot.solution, sort_keys=True))
    if not parts:
        return ""
    return hashlib.sha256("|".join(parts).encode()).hexdigest()
