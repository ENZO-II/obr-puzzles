"""
露克蕾西娅 · 谜题引擎 — Pydantic 数据模型

谜题模板 (Template) 和实例 (Instance) 的 schema。
D20 only，难度映射 DC 5~30。
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


# ═══════════════════════════════════════════════════════════════════
# 枚举
# ═══════════════════════════════════════════════════════════════════

class PuzzleFamily(str, Enum):
    LORE = "lore"
    ITEM = "item"
    MECHANISM = "mechanism"
    RIDDLE = "riddle"
    PATTERN = "pattern"
    COOP = "coop"


class PuzzleType(str, Enum):
    LORE_SLAB = "lore_slab"
    MULTI_KEY = "multi_key"
    CHAIN_MECHANISM = "chain_mechanism"
    RIDDLE_LOCK = "riddle_lock"
    RUNE_SEQUENCE = "rune_sequence"
    LEVER_LOGIC = "lever_logic"
    COOP_HOLD = "coop_hold"
    SYMBOL_MATCH = "symbol_match"
    FALSE_LEAD = "false_lead"


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    DEADLY = "deadly"


class SlotAccept(str, Enum):
    TOKEN = "token"
    KEY = "key"
    LEVER = "lever"
    RUNE = "rune"
    TEXT = "text"


class LifecycleSource(str, Enum):
    GENERATED = "generated"
    CRAFTED = "crafted"
    PROMOTED = "promoted"


# ═══════════════════════════════════════════════════════════════════
# D20 映射工具
# ═══════════════════════════════════════════════════════════════════

DIFFICULTY_DC_MAP = {
    Difficulty.EASY:   (5, 10),
    Difficulty.MEDIUM: (11, 16),
    Difficulty.HARD:   (17, 22),
    Difficulty.DEADLY: (23, 30),
}

DIFFICULTY_PARAMS_MAP = {
    Difficulty.EASY:   {"slots": (3, 4), "levers": (2, 3), "max_attempts": None},
    Difficulty.MEDIUM: {"slots": (4, 5), "levers": (4, 5), "max_attempts": 8},
    Difficulty.HARD:   {"slots": (5, 7), "levers": (6, 8), "max_attempts": 5},
    Difficulty.DEADLY: {"slots": (7, 9), "levers": (8, 10), "max_attempts": 3},
}


# ═══════════════════════════════════════════════════════════════════
# 子模型
# ═══════════════════════════════════════════════════════════════════

class SkillCheck(BaseModel):
    """技能检定联动"""
    skill: str
    dc: int = Field(ge=1, le=30)
    effect: str  # give_hint | reduce_dc | exclude_wrong
    hint_index: Optional[int] = None
    amount: Optional[int] = None


class Narrative(BaseModel):
    """叙事层"""
    setup: str
    twist: Optional[str] = None
    reward_discovery: Optional[str] = None


class Theme(BaseModel):
    """表现层"""
    flavor_name: str
    description: str
    ambient: Optional[str] = None
    difficulty_hint: Optional[str] = None


class PuzzleSlot(BaseModel):
    """谜题插槽"""
    id: str
    label: str
    accepts: SlotAccept = SlotAccept.TOKEN
    solution: Optional[dict] = None     # 模板为 null，实例填入
    is_trap: bool = False
    trap_effect: Optional[dict] = None
    wrong_feedback: str = "似乎不对……"
    correct_feedback: str = "完美契合！"


class ItemPoolEntry(BaseModel):
    """候选物品"""
    id: str
    label: str
    correct_for: Optional[str] = None   # 对应 slot.id
    is_trap_bait: bool = False
    is_decoy: bool = False


class Hint(BaseModel):
    """提示"""
    text: str
    reveal_condition: str  # skill_xxx | attempt_N | dm_discretion
    cost: Optional[str] = None


class CoopConfig(BaseModel):
    """多人协作配置"""
    min_players: Optional[int] = None
    roles: list[str] = Field(default_factory=list)
    requires_simultaneous: bool = False
    broadcast_mode: str = "live"


class OutcomeEffect(BaseModel):
    """成败效果"""
    message: str
    scene_update: Optional[str] = None
    reward_hint: Optional[str] = None
    effect: Optional[str] = None
    allow_retry: bool = False


class FailureConfig(BaseModel):
    """失败配置"""
    max_attempts: Optional[int] = None
    on_wrong_slot: Optional[dict] = None
    on_exhaust: Optional[OutcomeEffect] = None
    exhaust_items: Optional[str] = None


class Lifecycle(BaseModel):
    """生命周期追踪"""
    source: LifecycleSource = LifecycleSource.GENERATED
    verified: bool = False
    verified_at: Optional[str] = None
    usage_count: int = 0
    last_used: Optional[str] = None
    promoted_from: Optional[str] = None  # 晋升来源谜题 ID
    version: int = 1


# ═══════════════════════════════════════════════════════════════════
# 核心模型：模板 & 实例
# ═══════════════════════════════════════════════════════════════════

class PuzzleTemplate(BaseModel):
    """谜题模板 — 参数范围 + 生成规则，可复用"""
    id: str
    name: str
    type: PuzzleType
    families: list[PuzzleFamily] = Field(default_factory=list)
    difficulty: Difficulty = Difficulty.MEDIUM
    dc: int = Field(default=15, ge=1, le=30)
    theme: Theme
    narrative: Narrative
    skill_checks: list[SkillCheck] = Field(default_factory=list)
    slots: list[PuzzleSlot] = Field(default_factory=list)
    item_pool: list[ItemPoolEntry] = Field(default_factory=list)
    hints: list[Hint] = Field(default_factory=list)
    coop: CoopConfig = Field(default_factory=CoopConfig)
    on_success: OutcomeEffect
    on_failure: FailureConfig = Field(default_factory=FailureConfig)
    partial_progress: bool = True
    lifecycle: Lifecycle = Field(default_factory=Lifecycle)
    tags: list[str] = Field(default_factory=list)


class PuzzleInstance(BaseModel):
    """谜题实例 — 模板的具体化版本，含固定答案"""
    id: str
    template_id: str
    template_version: int = 1
    type: PuzzleType
    families: list[PuzzleFamily] = Field(default_factory=list)
    difficulty: Difficulty
    dc: int
    theme: Theme
    narrative: Narrative
    skill_checks: list[SkillCheck] = Field(default_factory=list)
    slots: list[PuzzleSlot]          # solution 已填入
    item_pool: list[ItemPoolEntry]   # 已洗牌
    hints: list[Hint]
    coop: CoopConfig
    on_success: OutcomeEffect
    on_failure: FailureConfig
    partial_progress: bool = True
    solution_hash: str = ""          # sha256，客户端验证用
    created_at: str = ""
    tags: list[str] = Field(default_factory=list)


# ═══════════════════════════════════════════════════════════════════
# API 请求/响应
# ═══════════════════════════════════════════════════════════════════

class GenerateRequest(BaseModel):
    """谜题生成请求"""
    type: PuzzleType
    difficulty: Difficulty = Difficulty.MEDIUM
    theme_hint: Optional[str] = None    # "森林神殿" "地下墓穴"
    narrative_seed: Optional[str] = None # DM 提供的叙事引子
    dc: Optional[int] = None            # 手动指定 DC


class GenerateResponse(BaseModel):
    """谜题生成响应"""
    instance: PuzzleInstance
    generated_at: str
    notes: str = ""


class TemplateListResponse(BaseModel):
    """模板列表"""
    templates: list[PuzzleTemplate]
    total: int


class PromoteRequest(BaseModel):
    """晋升请求——将实例提升为模板"""
    instance_id: str
    new_template_name: str
