"""
初始化数据 — 将首页 mock 数据写入数据库（跑一次即可）
"""
from sqlalchemy.orm import Session
from database import engine, DATABASE_URL
from models import Base, Product

# ============================================================
# 12 条商品数据（与 index.html 的 RAW_DATA 一致）
# ============================================================
SEED_DATA = [
    { "id":1,  "name":"梳齿板",     "drawingNo":"GPPS0046D002",      "model":"GPPS0046D002",      "quantity":1,   "supplier":"鑫达机电有限公司",     "description":"用于自动扶梯梳齿板组件，高强度耐磨材料制成，适用于重载扶梯场景，安装便捷，维护成本低。", "prices":[{"label":"市场价","value":60},{"label":"公司价格","value":53},{"label":"工厂价格","value":45}] },
    { "id":2,  "name":"梳齿板",     "drawingNo":"GPPS0046D001",      "model":"GPPS0046D001",      "quantity":10,  "supplier":"恒通部件制造厂",     "description":"高品质梳齿板配件，精密铸造工艺，表面硬化处理，具有优异的抗疲劳性能，适用于各类自动扶梯。", "prices":[{"label":"市场价","value":100},{"label":"公司价格","value":88},{"label":"工厂价格","value":75}] },
    { "id":3,  "name":"滚轮部件",   "drawingNo":"GPPS0045D001",      "model":"滚轮部件",          "quantity":30,  "supplier":"永利机电设备厂",     "description":"扶梯滚轮组件，采用进口轴承，运行平稳噪音低，寿命长达5年以上，支持定制规格。", "prices":[{"label":"市场价","value":20},{"label":"公司价格","value":18},{"label":"工厂价格","value":15}] },
    { "id":4,  "name":"滚轮部件",   "drawingNo":"GPPS0043D001",      "model":"滚轮部件",          "quantity":100, "supplier":"鸿昇精密机械有限公司", "description":"重型滚轮部件，适用于大吨位扶梯系统，整体锻造工艺，承载能力强，安全系数高。", "prices":[{"label":"市场价","value":999},{"label":"公司价格","value":879},{"label":"工厂价格","value":749}] },
    { "id":5,  "name":"导向块",     "drawingNo":"GPPS0041D001",      "model":"导向块",            "quantity":1,   "supplier":"鑫达机电有限公司",     "description":"精密导向块，用于扶梯导轨系统，尺寸精度高，安装误差小于0.1mm，保证运行顺畅。", "prices":[{"label":"市场价","value":13},{"label":"公司价格","value":11},{"label":"工厂价格","value":10}] },
    { "id":6,  "name":"滑轮群",     "drawingNo":"GPPS0040D001",      "model":"滑轮群",            "quantity":1,   "supplier":"恒通部件制造厂",     "description":"滑轮群组件，包含多组滑轮及配套轴承，适用于扶梯转向系统，耐磨耐腐蚀。", "prices":[{"label":"市场价","value":1},{"label":"公司价格","value":1},{"label":"工厂价格","value":1}] },
    { "id":7,  "name":"扶手带",     "drawingNo":"GPPS0038D002~00006", "model":"扶手带",           "quantity":1,   "supplier":"永利机电设备厂",     "description":"自动扶梯扶手带，采用优质橡胶材料，表面防滑处理，抗拉强度高，适应各种温度环境。", "prices":[{"label":"市场价","value":1},{"label":"公司价格","value":1},{"label":"工厂价格","value":1}] },
    { "id":8,  "name":"滑轮群",     "drawingNo":"GPPS0019D001",      "model":"滑轮群",            "quantity":1,   "supplier":"鸿昇精密机械有限公司", "description":"标准滑轮群组件，通用型设计，兼容多种扶梯型号，库存充足，交货周期短。", "prices":[{"label":"市场价","value":1},{"label":"公司价格","value":1},{"label":"工厂价格","value":1}] },
    { "id":9,  "name":"中间梳齿板", "drawingNo":"GPPS0017D002",      "model":"中间梳齿板",        "quantity":1,   "supplier":"鑫达机电有限公司",     "description":"中间梳齿板，用于扶梯踏板衔接部位，精密冲压成型，表面镀锌处理，防锈耐用。", "prices":[{"label":"市场价","value":1},{"label":"公司价格","value":1},{"label":"工厂价格","value":1}] },
    { "id":10, "name":"静电刷",     "drawingNo":"GPPS0012D001",      "model":"静电刷",            "quantity":1,   "supplier":"恒通部件制造厂",     "description":"工业静电刷，用于扶梯静电导出，导电性能优异，安装简便，有效防止静电积累。", "prices":[{"label":"市场价","value":1},{"label":"公司价格","value":1},{"label":"工厂价格","value":1}] },
    { "id":11, "name":"门电机控制器","drawingNo":"GPFS4505D001",     "model":"EV3200-2S0002A-B1", "quantity":1,   "supplier":"永利机电设备厂",     "description":"门电机控制器 EV3200 系列，支持变频调速，响应速度快，保护功能齐全，适用于各类自动门系统。", "prices":[{"label":"市场价","value":1},{"label":"公司价格","value":1},{"label":"工厂价格","value":1}] },
    { "id":12, "name":"滚轮",       "drawingNo":"GPFS4300D001",      "model":"Φ46_WOTS114001",   "quantity":1,   "supplier":"鸿昇精密机械有限公司", "description":"Φ46 规格滚轮，材质为聚氨酯包胶，耐磨静音，适用于扶梯及输送设备，可配套多种轴承规格。", "prices":[{"label":"市场价","value":1},{"label":"公司价格","value":1},{"label":"工厂价格","value":1}] },
]


def init():
    # 建表
    Base.metadata.create_all(engine)

    db = Session(engine)
    try:
        existing = db.query(Product).count()
        if existing > 0:
            print(f"数据库已有 {existing} 条数据，跳过初始化。如需重新初始化请先清空 products 表。")
            return

        for item in SEED_DATA:
            db.add(Product(**item))

        db.commit()
        print(f"成功写入 {len(SEED_DATA)} 条商品数据")
    except Exception as e:
        db.rollback()
        print(f"写入失败: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    init()
