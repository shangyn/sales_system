"""
FastAPI 接口服务
启动: uvicorn main:app --host 0.0.0.0 --port 8000 --reload
API 文档: http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import engine
from models import Product

app = FastAPI(title="国贸报价系统")

# 允许前端跨域访问（部署时改成前端实际地址）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/products")
def get_products(
    name:      str  = Query(None, description="产品名称（模糊）"),
    drawingNo: str  = Query(None, description="图号（模糊）"),
    model:     str  = Query(None, description="型号（模糊）"),
    supplier:  str  = Query(None, description="供应商（模糊）"),
    quantity:  int  = Query(None, description="起订量（精确）"),
    page:      int  = Query(1, ge=1, description="页码"),
    pageSize:  int  = Query(499, ge=1, le=500, description="每页条数"),
):
    db = Session(engine)
    try:
        q = db.query(Product)

        if name:
            q = q.filter(Product.name.contains(name))
        if drawingNo:
            q = q.filter(Product.drawingNo.contains(drawingNo))
        if model:
            q = q.filter(Product.model.contains(model))
        if supplier:
            q = q.filter(Product.supplier.contains(supplier))
        if quantity is not None:
            q = q.filter(Product.quantity == quantity)

        total = q.count()
        rows = q.offset((page - 1) * pageSize).limit(pageSize).all()

        return {
            "total": total,
            "page": page,
            "pageSize": pageSize,
            "data": [as_dict(r) for r in rows],
        }
    finally:
        db.close()


def as_dict(product):
    """将 ORM 对象转为字典（字段名与前端 PRODUCT_SCHEMA.api 一致）"""
    return {
        "id":          product.id,
        "name":        product.name,
        "drawingNo":   product.drawingNo,
        "model":       product.model,
        "quantity":    product.quantity,
        "supplier":    product.supplier,
        "description": product.description,
        "image":       product.image,
        "prices":      product.prices,
    }
