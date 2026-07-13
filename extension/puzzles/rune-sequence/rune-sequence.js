/**
 * 符文序列 · 谜题组件 v2
 *
 * 渲染 N 枚符文围成一圈，玩家按正确顺序逐一点击。
 * 显示顺序随机打乱——不会泄露答案。
 * 神秘学风格：炼金术元素符号 + 星座连线进度 + 毛玻璃弹窗。
 */

/* ─── 炼金术元素映射 ─── */
const ELEMENT_STYLE = {
  '火':  { color: '#e85d3a', glow: '#ff8a65', alchemy: '🜂', planet: '♂' },
  '水':  { color: '#4a9eda', glow: '#82b1ff', alchemy: '🜄', planet: '☽' },
  '风':  { color: '#7ec8a0', glow: '#a5d6c0', alchemy: '🜁', planet: '♃' },
  '土':  { color: '#8b7355', glow: '#c9a87c', alchemy: '🜃', planet: '♄' },
  '光':  { color: '#f0c040', glow: '#ffe082', alchemy: '☉', planet: '☉' },
  '暗':  { color: '#6b4f8a', glow: '#b39ddb', alchemy: '🜏', planet: '🜊' },
  '生命': { color: '#5a9e4b', glow: '#81c784', alchemy: '🜘', planet: '♀' },
  '死亡': { color: '#8c8c8c', glow: '#bdbdbd', alchemy: '🜐', planet: '☿' },
};

const DEFAULT_STYLE = { color: '#5c6bc0', glow: '#9fa8da', alchemy: '◈', planet: '⊕' };

/* ─── SVG 符文形状生成器 —— 每个符文按 shape 字段绘制几何图形 ─── */
const SHAPE_SVG = {
  '向上的三角形':   '<polygon points="16,4 28,24 4,24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>',
  '三道水平波纹':   '<path d="M4,8 Q10,4 16,8 Q22,12 28,8 M4,16 Q10,12 16,16 Q22,20 28,16 M4,24 Q10,20 16,24 Q22,28 28,24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>',
  '逆时针漩涡':     '<path d="M16,4 A12,12 0 1,1 4,16 A8,8 0 1,0 12,16 A4,4 0 1,1 10,18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
  '层叠的正方形':   '<rect x="6" y="6" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.2"/><rect x="11" y="11" width="10" height="10" fill="none" stroke="currentColor" stroke-width="1.2"/>',
  '十字放射线':     '<line x1="16" y1="2" x2="16" y2="10" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><line x1="16" y1="22" x2="16" y2="30" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><line x1="2" y1="16" x2="10" y2="16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><line x1="22" y1="16" x2="30" y2="16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="16" cy="16" r="4" fill="none" stroke="currentColor" stroke-width="1.5"/>',
  '内凹的椭圆':     '<ellipse cx="16" cy="16" rx="12" ry="10" fill="none" stroke="currentColor" stroke-width="1.5"/><ellipse cx="16" cy="18" rx="6" ry="4" fill="currentColor" opacity="0.4"/>',
  '分叉的藤蔓':     '<path d="M16,28 V16 Q16,10 12,6 M16,16 Q16,10 20,6 M12,6 Q8,4 8,8 M12,6 Q12,2 14,3 M20,6 Q24,4 24,8 M20,6 Q20,2 18,3" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>',
  '倒置的三角':     '<polygon points="16,28 28,6 4,6" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><line x1="16" y1="24" x2="16" y2="12" stroke="currentColor" stroke-width="1"/>',
};

function runeShapeSvg(shape) {
  return SHAPE_SVG[shape] || `<circle cx="16" cy="16" r="10" fill="none" stroke="currentColor" stroke-width="2"/>`;
}

/* ─── 内联样式 ─── */
const STYLES = `
.rune-puzzle {
  text-align: center; padding: 12px 0; user-select: none;
  position: relative; min-height: 280px;
}
/* 背景圆环 */
.rune-bg-ring {
  position: absolute; top: 50%; left: 50%; transform: translate(-50%,-50%);
  width: 200px; height: 200px; border-radius: 50%;
  border: 1px solid rgba(255,255,255,0.06);
  pointer-events: none;
}
.rune-bg-ring::after {
  content: ''; position: absolute; inset: -30px; border-radius: 50%;
  border: 1px solid rgba(255,255,255,0.03);
}
/* 符文圈 */
.rune-circle {
  display: flex; flex-wrap: wrap; justify-content: center; gap: 12px;
  margin: 8px 0; position: relative; z-index: 1;
}
.rune-btn {
  width: 72px; height: 90px; border-radius: 14px;
  border: 1px solid rgba(255,255,255,0.06);
  background: rgba(255,255,255,0.02);
  cursor: pointer; display: flex; flex-direction: column;
  align-items: center; justify-content: center; gap: 3px;
  transition: all 0.25s ease; position: relative;
  backdrop-filter: blur(4px);
}
.rune-btn:hover {
  transform: translateY(-3px);
  border-color: rgba(255,255,255,0.2);
  background: rgba(255,255,255,0.05);
  box-shadow: 0 4px 20px rgba(0,0,0,0.2);
}
.rune-btn:active { transform: scale(0.95); }
.rune-btn.correct {
  border-color: var(--glow);
  background: color-mix(in srgb, var(--color) 12%, transparent);
  box-shadow: 0 0 28px var(--glow), inset 0 0 16px rgba(255,255,255,0.03);
  animation: rune-pulse 0.7s ease;
}
.rune-btn.correct .rune-glyph { color: var(--glow); }
.rune-btn.wrong {
  animation: rune-shake 0.5s ease;
  border-color: #c05050;
  box-shadow: 0 0 16px rgba(192,80,80,0.3);
}
.rune-glyph {
  color: rgba(255,255,255,0.35); transition: color 0.3s ease;
}
.rune-btn:hover .rune-glyph { color: rgba(255,255,255,0.55); }
.rune-alchemy {
  font-size: 0.7rem; opacity: 0.35; line-height: 1;
  transition: opacity 0.3s;
}
.rune-btn:hover .rune-alchemy { opacity: 0.6; }
.rune-label {
  font-size: 0.58rem; color: rgba(255,255,255,0.45);
  letter-spacing: 0.04em;
}
/* 星座连线进度 */
.constellation {
  display: flex; align-items: center; justify-content: center; gap: 4px;
  margin: 16px 0; position: relative; z-index: 1;
}
.constellation-dot {
  width: 10px; height: 10px; border-radius: 50%;
  border: 1px solid rgba(255,255,255,0.15);
  background: transparent; transition: all 0.4s ease;
  position: relative;
}
.constellation-dot.filled {
  background: var(--glow, #e2b04a);
  border-color: var(--glow, #e2b04a);
  box-shadow: 0 0 10px var(--glow, #e2b04a);
}
.constellation-dot::after {
  content: ''; position: absolute; left: 12px; top: 50%;
  width: 8px; height: 1px; background: rgba(255,255,255,0.08);
}
.constellation-dot:last-child::after { display: none; }
/* 尝试计数 */
.attempt-bar {
  display: flex; align-items: center; justify-content: center; gap: 6px;
  font-size: 0.7rem; color: rgba(255,255,255,0.35);
  position: relative; z-index: 1;
}
.attempt-mark {
  width: 6px; height: 6px; border-radius: 50%;
  background: rgba(255,255,255,0.12);
  transition: background 0.3s;
}
.attempt-mark.used { background: rgba(192,80,80,0.5); }
.attempt-mark.current { background: #e2b04a; animation: rune-pulse 1.5s infinite; }
/* 提示面板 */
.hint-panel {
  margin-top: 14px; position: relative; z-index: 1;
  text-align: center;
}
.hint-trigger {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 6px 14px; border-radius: 20px;
  border: 1px solid rgba(255,255,255,0.08);
  background: rgba(255,255,255,0.03);
  color: rgba(255,255,255,0.4); cursor: pointer;
  font-size: 0.72rem; font-family: inherit;
  transition: all 0.25s;
}
.hint-trigger:hover {
  border-color: rgba(255,255,255,0.2);
  color: rgba(255,255,255,0.7);
  background: rgba(255,255,255,0.06);
}
.hint-trigger .hint-count { color: #e2b04a; font-weight: 600; }
.hint-list { margin-top: 8px; }
.hint-item {
  margin: 6px 0; padding: 8px 14px; border-radius: 10px;
  background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.06);
  font-size: 0.72rem; color: rgba(255,255,255,0.6); line-height: 1.5;
  animation: hint-in 0.4s ease; text-align: left;
}
.hint-item.auto-reveal { border-color: rgba(192,80,80,0.2); background: rgba(192,80,80,0.05); }
@keyframes hint-in { from { opacity: 0; transform: translateY(-6px); } to { opacity: 1; transform: translateY(0); } }

/* 毛玻璃弹窗 —— fixed 定位，相对视口居中 */
.rune-overlay {
  position: fixed; inset: 0; z-index: 9999;
  display: flex; align-items: center; justify-content: center;
  background: rgba(10,10,20,0.35); cursor: pointer;
  animation: overlay-fade 0.3s ease;
}
.rune-toast {
  max-width: 280px; padding: 20px 24px; border-radius: 14px;
  text-align: center; cursor: default;
  backdrop-filter: blur(20px) saturate(160%);
  -webkit-backdrop-filter: blur(20px) saturate(160%);
  border: 1px solid rgba(255,255,255,0.1);
  animation: toast-in 0.4s ease;
}
.rune-toast.solved {
  background: rgba(90,158,111,0.12);
  border-color: rgba(90,158,111,0.3);
}
.rune-toast.failed {
  background: rgba(192,80,80,0.12);
  border-color: rgba(192,80,80,0.3);
}
.rune-toast .toast-icon { font-size: 2rem; margin-bottom: 6px; }
.rune-toast .toast-msg {
  font-size: 0.82rem; color: rgba(255,255,255,0.85);
  line-height: 1.5;
}
/* 动画 */
@keyframes rune-pulse {
  0%,100% { transform: scale(1); } 50% { transform: scale(1.12); }
}
@keyframes rune-shake {
  0%,100% { transform: translateX(0); }
  20%,60% { transform: translateX(-5px); }
  40%,80% { transform: translateX(5px); }
}
@keyframes toast-in {
  from { opacity: 0; transform: translateY(12px) scale(0.95); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}
`;

/**
 * 洗牌函数
 */
function shuffle(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

/**
 * 加载符文序列谜题到容器
 */
export async function renderRuneSequence(puzzle, container, { onSolved, onFailed, broadcastFn } = {}) {
  // 注入样式
  if (!document.getElementById('rune-seq-styles')) {
    const style = document.createElement('style');
    style.id = 'rune-seq-styles';
    style.textContent = STYLES;
    document.head.appendChild(style);
  }

  const slots = puzzle.slots || [];
  const maxAttempts = puzzle.on_failure?.max_attempts || 5;
  let currentStep = 0;
  let attempts = 0;

  // ⚠️ 显示顺序随机打乱——不泄露答案
  const displayOrder = shuffle(slots.map((s, i) => i));

  // 构建 UI
  container.style.position = 'relative';
  container.innerHTML = `
    <div class="rune-puzzle">
      <div class="rune-bg-ring"></div>
      <div class="rune-circle" id="rune-circle"></div>
      <div class="constellation" id="constellation">
        ${slots.map(() => '<div class="constellation-dot"></div>').join('')}
      </div>
      <div class="attempt-bar" id="attempt-bar">
        ${Array.from({length: maxAttempts}, (_, i) =>
          `<span class="attempt-mark${i === attempts ? ' current' : ''}" data-attempt="${i}"></span>`
        ).join('')}
      </div>
      <div class="hint-panel" id="hint-panel">
        <button class="hint-trigger" id="hint-trigger">
          🔍 寻求线索 <span class="hint-count">(${puzzle.hints?.length || 0})</span>
        </button>
        <div class="hint-list" id="hint-list"></div>
      </div>
    </div>
  `;

  const circle = container.querySelector('#rune-circle');
  const stars = container.querySelectorAll('.constellation-dot');
  const marks = container.querySelectorAll('.attempt-mark');
  const hintList = container.querySelector('#hint-list');
  const hintTrigger = container.querySelector('#hint-trigger');

  // 提示状态
  const hints = puzzle.hints || [];
  let revealedHints = 0;

  // 手动点击揭示下一条提示
  hintTrigger.addEventListener('click', () => revealNextHint('manual'));

  // 自动揭示尝试次数触发的提示
  function checkAttemptHints() {
    for (const h of hints) {
      const cond = h.reveal_condition || '';
      const match = cond.match(/^attempt_(\d+)$/);
      if (match && attempts >= parseInt(match[1])) {
        const idx = hints.indexOf(h);
        if (idx >= revealedHints) {
          revealHint(idx, 'auto');
        }
      }
    }
  }

  function revealNextHint(source) {
    if (revealedHints >= hints.length) {
      hintTrigger.textContent = '✨ 线索已耗尽';
      hintTrigger.disabled = true;
      return;
    }
    revealHint(revealedHints, source);
  }

  function revealHint(idx, source) {
    if (idx >= hints.length) return;
    const h = hints[idx];
    const el = document.createElement('div');
    el.className = 'hint-item' + (source === 'auto' ? ' auto-reveal' : '');
    el.textContent = h.text;
    hintList.appendChild(el);
    revealedHints = Math.max(revealedHints, idx + 1);

    // 更新按钮文字
    const remaining = hints.length - revealedHints;
    if (remaining > 0) {
      hintTrigger.innerHTML = `🔍 寻求线索 <span class="hint-count">(${remaining})</span>`;
    } else {
      hintTrigger.textContent = '✨ 线索已耗尽';
      hintTrigger.disabled = true;
    }
  }

  // 渲染符文按钮（按打乱的顺序）
  displayOrder.forEach((slotIdx) => {
    const slot = slots[slotIdx];
    const sol = slot.solution || {};
    const element = sol.element || '';
    const shape = sol.shape || '';
    const st = ELEMENT_STYLE[element] || DEFAULT_STYLE;
    const svgMarkup = runeShapeSvg(shape);

    const btn = document.createElement('div');
    btn.className = 'rune-btn';
    btn.dataset.slotId = slot.id;
    btn.dataset.slotIdx = slotIdx;
    btn.style.setProperty('--color', st.color);
    btn.style.setProperty('--glow', st.glow);
    btn.innerHTML = `
      <svg class="rune-glyph" viewBox="0 0 32 32" width="40" height="40">
        ${svgMarkup}
      </svg>
      <span class="rune-alchemy">${st.alchemy}</span>
      <span class="rune-label">${sol.rune_name || '???'}</span>
    `;

    btn.addEventListener('click', () => handleRuneClick(slot, btn, st));
    circle.appendChild(btn);
  });

  /* ─── 点击处理 ─── */
  function handleRuneClick(slot, btn, st) {
    if (container.querySelector('.rune-toast')) return;

    const correctSlot = slots[currentStep];
    if (!correctSlot) return;

    if (slot.id === correctSlot.id) {
      // ✅ 正确
      btn.classList.add('correct');
      stars[currentStep].classList.add('filled');
      stars[currentStep].style.setProperty('--glow', st.glow);
      currentStep++;

      broadcastFn?.('slot-update', { puzzleId: puzzle.id, step: currentStep, slotId: slot.id, correct: true });

      if (currentStep >= slots.length) {
        setTimeout(() => showToast('solved'), 600);
      }
    } else {
      // ❌ 错误
      btn.classList.add('wrong');
      attempts++;
      updateAttemptMarks();
      checkAttemptHints();

      broadcastFn?.('slot-update', { puzzleId: puzzle.id, step: currentStep, slotId: slot.id, correct: false });

      setTimeout(() => {
        btn.classList.remove('wrong');
        resetProgress();
      }, 650);

      if (attempts >= maxAttempts) {
        setTimeout(() => showToast('failed'), 750);
      }
    }
  }

  function resetProgress() {
    currentStep = 0;
    circle.querySelectorAll('.rune-btn').forEach(b => b.classList.remove('correct'));
    stars.forEach(s => { s.classList.remove('filled'); s.style.removeProperty('--glow'); });
  }

  function updateAttemptMarks() {
    marks.forEach((m, i) => {
      m.classList.remove('current');
      if (i < attempts) m.classList.add('used');
    });
    if (attempts < maxAttempts) marks[attempts]?.classList.add('current');
  }

  function showToast(type) {
    const isSolved = type === 'solved';
    const overlay = document.createElement('div');
    overlay.className = 'rune-overlay';
    overlay.innerHTML = `
      <div class="rune-toast ${type}">
        <div class="toast-icon">${isSolved ? '✨' : '💔'}</div>
        <div class="toast-msg">${
          isSolved
            ? (puzzle.on_success?.message || '封印解开了！')
            : (puzzle.on_failure?.on_exhaust?.message || '封印永远封死了……')
        }</div>
      </div>
    `;
    // 点击 overlay 背景关闭（点卡片本身不触发）
    const toastEl = overlay.querySelector('.rune-toast');
    toastEl?.addEventListener('click', (e) => e.stopPropagation());
    overlay.addEventListener('click', () => {
      overlay.style.opacity = '0';
      overlay.style.transition = 'opacity 0.2s ease';
      setTimeout(() => overlay.remove(), 200);
    });
    container.appendChild(overlay);

    if (isSolved) onSolved?.(puzzle.id);
    else onFailed?.(puzzle.id);
  }
}
