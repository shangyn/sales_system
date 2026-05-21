"""
数据库连接配置
本地开发用 SQLite，服务器部署换 MySQL：改 DATABASE_URL 即可
"""
from sqlalchemy import create_engine

# ============================================================
# 数据库连接 — 部署时改这里
# ============================================================

# 本地 SQLite（免安装，开箱即用）
DATABASE_URL = "sqlite:///./data.db"

# 服务器 MySQL（宝塔安装后，替换下面的信息）
# DATABASE_URL = "mysql+pymysql://system_user:rahwh74RWw87bpza@127.0.0.1:3306/sales_system"

# ============================================================

engine = create_engine(
    DATABASE_URL,
    echo=False,            # True 可看 SQL 日志
    pool_size=5,           # 连接池大小
    pool_recycle=3600,     # 连接回收时间（秒）
)
