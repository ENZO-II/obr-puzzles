/**
 * 露克蕾西娅 · 谜题工具箱 — 客户端谜题引擎
 *
 * 职责：
 * 1. 根据谜题类型加载对应的谜题渲染组件
 * 2. 管理谜题状态机（idle → active → solved / failed）
 * 3. 玩家操作通过 broadcast 同步给所有玩家
 * 4. 解谜/失败后通知 background 更新场景标记
 */

const CHANNEL = 'com.lucrezia.puzzle-toolbox';

/** 谜题状态机 */
const PuzzleState = Object.freeze({
  IDLE: 'idle',
  ACTIVE: 'active',
  SOLVED: 'solved',
  FAILED: 'failed',
});

/**
 * 加载谜题到指定容器
 * @param {Object} puzzle - PuzzleInstance 数据
 * @param {HTMLElement} container - 渲染目标
 */
export async function loadPuzzle(puzzle, container) {
  if (!puzzle || !puzzle.type) {
    container.innerHTML = '<div class="placeholder"><p>无效的谜题数据</p></div>';
    return;
  }

  // Broadcast 回调（在 popover/OBR 环境中可用，本地测试时降级）
  const broadcastFn = async (action, data) => {
    try {
      const OBR = await import('https://cdn.jsdelivr.net/npm/@owlbear-rodeo/sdk@3/+esm');
      await OBR.broadcast.sendMessage(`${CHANNEL}/${action}`, {
        puzzleId: puzzle.id,
        ...data,
        timestamp: Date.now(),
      });
    } catch (err) {
      console.debug('Broadcast 不可用（本地测试模式）:', err.message);
    }
  };

  const callbacks = {
    onSolved: (id) => broadcastFn('puzzle-solved', { puzzleId: id }),
    onFailed: (id) => broadcastFn('puzzle-failed', { puzzleId: id }),
    broadcastFn,
  };

  // 根据类型分发到对应组件
  switch (puzzle.type) {
    case 'rune_sequence': {
      const { renderRuneSequence } = await import('../puzzles/rune-sequence/rune-sequence.js?v=2');
      await renderRuneSequence(puzzle, container, callbacks);
      break;
    }
    case 'lever_logic':
      container.innerHTML = `<div class="placeholder"><p>🎚️ 拉杆逻辑谜题</p><small>组件开发中…</small></div>`;
      break;
    case 'lore_slab':
      container.innerHTML = `<div class="placeholder"><p>🏛️ 圣物石板谜题</p><small>组件开发中…</small></div>`;
      break;
    case 'symbol_match':
      container.innerHTML = `<div class="placeholder"><p>🔣 符号匹配谜题</p><small>组件开发中…</small></div>`;
      break;
    case 'riddle_lock':
      container.innerHTML = `<div class="placeholder"><p>📜 谜语之锁</p><small>组件开发中…</small></div>`;
      break;
    case 'multi_key':
      container.innerHTML = `<div class="placeholder"><p>🗝️ 多钥之锁</p><small>组件开发中…</small></div>`;
      break;
    case 'chain_mechanism':
      container.innerHTML = `<div class="placeholder"><p>⚙️ 连锁机关</p><small>组件开发中…</small></div>`;
      break;
    case 'coop_hold':
      container.innerHTML = `<div class="placeholder"><p>👥 协作按压</p><small>组件开发中…</small></div>`;
      break;
    case 'false_lead':
      container.innerHTML = `<div class="placeholder"><p>🪤 识破谎言</p><small>组件开发中…</small></div>`;
      break;
    default:
      container.innerHTML = `<div class="placeholder"><p>🧩 ${puzzle.type}</p><small>未知类型</small></div>`;
  }
}
