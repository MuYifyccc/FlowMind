from __future__ import annotations

from flask import Flask

from .api.routes import api_bp
from .utils.config import Settings, get_settings
from .utils.celery_app import make_celery
from .utils.db import init_db, create_all


celery = None


def create_app(settings: Settings | None = None) -> Flask:
    app = Flask(__name__)

    cfg = settings or get_settings()
    app.config["FLOWMIND_SETTINGS"] = cfg

    app.register_blueprint(api_bp, url_prefix="/api")

    init_db(cfg)
    # 开发环境自动建表，方便开箱即用
    try:
        create_all()
    except RuntimeError:
        # 在某些只初始化 Celery 而未连接数据库的场景下可以忽略
        pass

    global celery
    celery = make_celery(app, cfg)

    return app


def get_celery():
    return celery
