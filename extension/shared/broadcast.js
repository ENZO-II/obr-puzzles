/**
 * 露克蕾西娅 · 谜题工具箱 — Broadcast 同步封装
 *
 * OBR.broadcast 信道的语义封装。
 * 谜题交互中的每个操作类型对应一个 channel。
 */

const CHANNELS = {
  PUZZLE_STATE: 'com.lucrezia.puzzle-toolbox/puzzle-state',
  PUZZLE_SOLVED: 'com.lucrezia.puzzle-toolbox/puzzle-solved',
  PUZZLE_FAILED: 'com.lucrezia.puzzle-toolbox/puzzle-failed',
  SLOT_UPDATE: 'com.lucrezia.puzzle-toolbox/slot-update',
  HINT_REVEALED: 'com.lucrezia.puzzle-toolbox/hint-revealed',
};

/**
 * 发送谜题状态更新（如：某个符文被点亮）
 */
export async function broadcastState(puzzleId, statePatch) {
  const OBR = await import('https://cdn.jsdelivr.net/npm/@owlbear-rodeo/sdk@3/+esm');
  await OBR.broadcast.sendMessage(CHANNELS.PUZZLE_STATE, {
    puzzleId,
    ...statePatch,
    timestamp: Date.now(),
  });
}

/**
 * 宣告谜题已解开
 */
export async function broadcastSolved(puzzleId, solvedBy) {
  const OBR = await import('https://cdn.jsdelivr.net/npm/@owlbear-rodeo/sdk@3/+esm');
  await OBR.broadcast.sendMessage(CHANNELS.PUZZLE_SOLVED, {
    puzzleId,
    solvedBy,
    timestamp: Date.now(),
  });
}

/**
 * 宣告谜题失败
 */
export async function broadcastFailed(puzzleId, reason) {
  const OBR = await import('https://cdn.jsdelivr.net/npm/@owlbear-rodeo/sdk@3/+esm');
  await OBR.broadcast.sendMessage(CHANNELS.PUZZLE_FAILED, {
    puzzleId,
    reason,
    timestamp: Date.now(),
  });
}

/**
 * 同步插槽更新（如：玩家在石板凹槽放入了一个徽记）
 */
export async function broadcastSlotUpdate(puzzleId, slotId, action, playerId) {
  const OBR = await import('https://cdn.jsdelivr.net/npm/@owlbear-rodeo/sdk@3/+esm');
  await OBR.broadcast.sendMessage(CHANNELS.SLOT_UPDATE, {
    puzzleId,
    slotId,
    action,  // 'place' | 'remove'
    playerId,
    timestamp: Date.now(),
  });
}

/**
 * 同步提示揭示
 */
export async function broadcastHintRevealed(puzzleId, hintIndex) {
  const OBR = await import('https://cdn.jsdelivr.net/npm/@owlbear-rodeo/sdk@3/+esm');
  await OBR.broadcast.sendMessage(CHANNELS.HINT_REVEALED, {
    puzzleId,
    hintIndex,
    timestamp: Date.now(),
  });
}

/**
 * 监听某个 channel
 */
export function onChannel(channel, callback) {
  // 在 background.html 或 popover.html 中调用
  // OBR.broadcast.onMessage(channel, callback)
}

export { CHANNELS };
