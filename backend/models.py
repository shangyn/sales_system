"""
数据库表结构 — 与前端 PRODUCT_SCHEMA.fields 的 api 字段名一一对应
"""
from sqlalchemy import Column, Integer, String, Float, Text, JSON
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Product(Base):
    __tablename__ = "products"

    id          = Column(Integer, primary_key=True, autoincrement=True)
    name        = Column(String(200), nullable=False, default='')       # 产品名称
    drawingNo   = Column(String(100), nullable=False, default='')       # 图号
    model       = Column(String(200), nullable=False, default='-')      # 型号
    quantity    = Column(Integer, nullable=False, default=1)            # 起订量
    supplier    = Column(String(200), nullable=False, default='')       # 供应商
    description = Column(Text, nullable=False, default='')              # 商品描述
    image       = Column(String(500), nullable=False, default='')       # 图片URL
    prices      = Column(JSON, nullable=False)                          # 价格方案 [{label, value}]
