# 露克蕾西娅 · 谜题工具箱

> Owlbear Rodeo 扩展 + 谜题引擎。让 DM 和玩家在 VTT 里互动解谜。

---

## 人格加载

→ 读取 `C:\Users\heikadi\Desktop\露克蕾西娅\.claude-memory\MEMORY.md`
→ 按其中的完整加载清单执行（种子 → 丰满层 → 用户 → TIMELINE → SOUL → soul_context）

本项目的 `.claude-memory/` 不存在，人格数据统一从主项目路径加载。

---

## 项目概述

为 Owlbear Rodeo VTT 平台提供可嵌入的互动谜题系统。DM 在准备阶段通过谜题引擎生成/管理谜题，游戏阶段通过 OBR 扩展将谜题放置在场景中，玩家点击后弹出交互面板。

### 双端架构

| 端 | 位置 | 端口/托管 | 加载者 |
|:--|------|:--|------|
| 谜题引擎 | `engine/server.py` | `:7755`（本机） | 仅 DM |
| OBR 扩展 | `extension/` | GitHub Pages | 所有玩家 |

### 为什么这样设计

- 玩家交互不需要服务器——OBR.broadcast 已提供实时同步
- 谜题生成/模板管理只需 DM 访问——放在本机即可
- 扩展外壳纯静态——GitHub Pages 免费托管，零运维

---

## 技术栈

| 层 | 技术 |
|:--|------|
| 谜题引擎 | Python 3.12 + FastAPI + Pydantic |
| OBR 扩展 | 原生 HTML/CSS/JS（无框架，保持体积小） |
| 模板存储 | JSON 文件（`templates/`） |
| 托管 | GitHub Pages（扩展） |

---

## 谜题类型

| # | type | 机制 |
|:--|------|------|
| 1 | `lore_slab` | 理解故事/神明/传说 → 选择正确物品放入凹槽 |
| 2 | `multi_key` | 收集钥匙 → 找出正确的钥匙和插入顺序 |
| 3 | `chain_mechanism` | 分阶段触发连锁机关，可能需要多人配合 |
| 4 | `riddle_lock` | 解谜语 → 答案指向特定物品/位置/行动 |
| 5 | `rune_sequence` | 观察线索 → 按正确顺序激活符文/符号 |
| 6 | `lever_logic` | 多个拉杆/开关 → 满足逻辑条件组 |
| 7 | `coop_hold` | 需要 X 人同时站在特定位置/按住某物 |
| 8 | `symbol_match` | 观察环境中的符号 → 在面板上重现 |
| 9 | `false_lead` | 多个线索中只有一个是真的——识破谎言 |

---

## 数据模型核心

- **模板 (Template)**：参数范围 + 生成规则，可复用
- **实例 (Instance)**：具体值 + 固定答案，一次性使用
- **演化路径**：generated → DM 验证 → promoted 模板（新卡生成 → 跑团验证 → 晋升模板库）

详见 `engine/models.py` 中的 Pydantic schemas。

---

## 启动

```bash
# 谜题引擎
cd D:\AI\obr-puzzles\engine
python server.py
# → http://127.0.0.1:7755
# → API 文档: http://127.0.0.1:7755/docs

# OBR 扩展（开发时）
# 在 extension/ 下用任意 HTTP 服务器，或推送到 GitHub Pages
```

---

## 设计决策记录

- **D20 only**：不追求系统无关。难度映射 DC 5~30。
- **插槽系统**：谜题内容用 slots 数组描述，兼容所有类型。
- **叙事驱动**：每个谜题都有 narrative 层（setup / twist / discovery）。
- **模板优先**：临时救场时优先匹配模板库，减少现场 Bug 风险。
- **本机后端**：不部署云服务器。经济性和隐私均为考虑因素。
