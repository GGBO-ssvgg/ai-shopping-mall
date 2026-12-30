"""
智选商城 · CORS 中间件
允许前端开发服务器跨域访问。
Docker 部署时通过 Nginx 同源代理，CORS 仅用于开发模式。
"""

import os
import re
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


def setup_cors(app: FastAPI) -> None:
    """配置 CORS 中间件。"""
    allow_origins = [
        "http://localhost:5173",    # Vite 开发服务器
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:80",      # Docker Nginx
        "http://127.0.0.1:80",
    ]

    allow_credentials = True

    # Docker / Cloudflare Tunnel 部署：需要允许任意域名访问
    # ⚠️ allow_credentials=True 不能与 allow_origins=["*"] 同时使用（CORS 规范限制）
    # 因此使用正则匹配 allow_origin_regex 来允许所有源
    if os.getenv("CORS_ALLOW_ALL", "false").lower() == "true":
        allow_origins = ["*"]
        allow_credentials = False  # 禁用 credentials，前端通过 localStorage Token 传递

    app.add_middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_credentials=allow_credentials,
        allow_methods=["*"],
        allow_headers=["*"],
    )
