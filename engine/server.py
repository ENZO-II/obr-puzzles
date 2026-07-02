"""
露克蕾西娅 · 谜题引擎 — FastAPI 入口

启动: python server.py  或  uvicorn engine.server:app --host 127.0.0.1 --port 7755
"""

import sys
from pathlib import Path

# 确保 engine/ 在 Python 路径中
ENGINE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = ENGINE_DIR.parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.puzzles import router as puzzles_router

app = FastAPI(
    title="露克蕾西娅 · 谜题引擎",
    description="谜题生成、模板管理、验证——为 Owlbear Rodeo 谜题工具箱提供后端。",
    version="0.1.0",
    docs_url="/docs",
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API 路由
app.include_router(puzzles_router)


# ═══════════════════════════════════════════════════════════════════
# 健康检查
# ═══════════════════════════════════════════════════════════════════

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "lucrezia-puzzle-engine",
        "version": "0.1.0",
    }


# ═══════════════════════════════════════════════════════════════════
# 启动
# ═══════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import uvicorn
    print("🌙 露克蕾西娅 · 谜题引擎")
    print("================================")
    print("  API 文档: http://127.0.0.1:7755/docs")
    print("  健康检查: http://127.0.0.1:7755/health")
    print("================================")
    uvicorn.run(
        "server:app",
        host="127.0.0.1",
        port=7755,
        reload=True,  # 开发阶段热重载
        log_level="info",
    )
