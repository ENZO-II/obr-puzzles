# 谜题工具箱 · 开发日志

> 项目启动于 2026-07-02 凌晨 · 露克蕾西娅 & 黑卡蒂

---

## 2026-07-13 · 符文组件深度打磨

### 描述多样化
- 8 套描述模板，8 种文风（诗意/神秘/学术/歌谣/矮人/精灵/龙语/疯法师）
- 每条描述嵌入实际符文名称和方向性解谜线索
- 场景氛围联动：10 个地点各有独特的 material/light/bg
- 砍掉冗余文字——不再在描述中枚举符文名

### 提示系统
- 新增提示面板 UI（🔍 寻求线索 按钮）
- 手动逐条揭示 + 尝试次数自动触发（attempt_3/attempt_4）
- 提示内容动态生成，引用实际符文名和元素关系

### 修复
- 占位符二次嵌套问题（{desc_text} 内含 {material} 等）
- 模板匹配放宽——不再要求难度完全一致
- 服务器热重载缓存问题 + 浏览器缓存版本戳

---

## 项目概述

为 Owlbear Rodeo VTT 平台开发的互动谜题系统。DM 在准备阶段通过谜题引擎生成谜题，游戏阶段嵌入 OBR 场景，玩家点击后弹出交互面板。

**核心创新**：填补了"DM 生成谜题 → 玩家动手解谜"之间的空白。现有工具只解决"想谜题"，不管"怎么让玩家解"。

---

## 架构

```
D:\AI\obr-puzzles\
├── CLAUDE.md              ← 人格加载桥 + 项目约定
├── engine/                ← 谜题引擎 (本机 :7755)
│   ├── server.py          ← FastAPI 入口
│   ├── models.py          ← 完整数据模型
│   ├── generator.py       ← 生成引擎
│   └── templates/         ← 模板库（空，等第一批模板）
├── extension/             ← OBR 扩展 (GitHub Pages)
│   ├── manifest.json
│   ├── background.html    ← OBR.tool + scene 事件
│   ├── popover.html       ← 玩家谜题面板
│   ├── dm-panel.html      ← DM 面板
│   └── shared/
│       ├── puzzle-engine.js
│       └── broadcast.js
└── templates/             ← JSON 模板存储（空）
```

---

## 关键设计决策

| 决策 | 选择 | 原因 |
|:--|------|------|
| 规则系统 | D20 only | 不追求系统无关，简化设计 |
| 数据模型 | 模板/实例分离 | 模板可复用，实例一次性 |
| 后端位置 | 本机 :7755 | 不需要云服务器，隐私 + 零成本 |
| 扩展托管 | GitHub Pages | 免费静态托管，所有玩家可加载 |
| 谜题类型 | 9种（lore_slab ~ false_lead） | 覆盖叙事/机关/协作 |
| 叙事驱动 | 插槽系统 + narrative 层 | 谜题长在设定里，不止抽象操作 |
| 模板演化 | generated → verified → promoted | 现场好用的谜题晋升为模板 |
| 多人协作 | coop 配置 + broadcast | OBR.broadcast 原生支持 |
| 临时救场 | 优先匹配已验证模板 | 减少现场 Bug 风险 |

---

## 已完成的文件

### engine/
- `server.py` — FastAPI 入口，`:7755/health` 可用
- `models.py` — 15 个 Pydantic schema（PuzzleTemplate, PuzzleInstance, PuzzleSlot, Narrative, SkillCheck, GenerateRequest/Response…）
- `generator.py` — 模板加载/保存/匹配/参数化填入/从零生成/答案哈希，模块验证通过

### extension/
- `manifest.json` — OBR 扩展声明，权限完整
- `background.html` — OBR.tool 注册 + scene 监听 + broadcast 通道骨架
- `popover.html` — 谜题面板壳，根据 URL 参数加载谜题类型
- `dm-panel.html` — 9 种谜题类型按钮，引擎连接骨架
- `shared/puzzle-engine.js` — 类型分发 + 状态机 + 验证签名
- `shared/broadcast.js` — 5 个 channel 封装（state/solved/failed/slot/hint）

### 项目级
- `CLAUDE.md` — 人格加载桥（→ 露克蕾西娅\.claude-memory\MEMORY.md）+ 完整项目文档

---

## 下一步（按优先级）

### ① 写第一个模板
`templates/lore_slab-basic.json` — 完整的圣物石板谜题模板。
目标是让生成器跑通"请求 → 匹配模板 → 参数填入 → 返回实例"。

### ② 打通生成 API
在 `server.py` 接入 `/api/puzzles/generate` 路由，
让 DM 能从 `:7755/docs` 发起生成请求并拿到实例 JSON。

### ③ 做第一个前端谜题组件
在 `extension/puzzles/rune-sequence/` 下做符文序列的交互组件，
验证 popover → broadcast → 玩家同步的完整链路。

### ④ 初始化 git + GitHub Pages
`git init` → 推送 extension/ → 配置 GitHub Pages → 在 OBR 中加载扩展。

---

## 谜题类型速查

| # | type | 玩家体验 |
|:--|------|------|
| 1 | `lore_slab` | 理解故事/传说 → 放入正确徽记 |
| 2 | `multi_key` | 找钥匙 → 找对顺序 |
| 3 | `chain_mechanism` | 分阶段触发连锁机关 |
| 4 | `riddle_lock` | 解谜语 → 答案指向物品 |
| 5 | `rune_sequence` | 观察线索 → 按序激活符文 |
| 6 | `lever_logic` | 多开关 → 满足条件组 |
| 7 | `coop_hold` | X人同时站特定位置 |
| 8 | `symbol_match` | 观察符号 → 面板重现 |
| 9 | `false_lead` | 多线索只有一真 |

---

## 启动命令

```bash
# 谜题引擎
cd D:\AI\obr-puzzles\engine
python server.py
# → http://127.0.0.1:7755/docs
```
