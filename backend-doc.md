# 后台开发文档

## 一、整体架构

```
用户浏览器                    服务器
┌──────────────┐   fetch     ┌─────────────────────┐
│  index.html  │ ──────────► │  FastAPI (Python)   │
│  cart.html   │ ◄────────── │   ↓                 │
└──────────────┘   JSON      │  数据库             │
                             └─────────────────────┘
```

- **前端**：现有 HTML 页面，删除 `RAW_DATA` mock 数据，改为 `fetch('/api/products')`
- **后端**：Python FastAPI，提供 RESTful API
- **数据库**：本地开发用 SQLite（零安装），服务器部署换 MySQL

---

## 二、文件结构

```
E:\sale_system\
├── index.html
├── cart.html
├── js/
│   └── xlsx.full.min.js
└── backend/
    ├── requirements.txt   # Python 依赖包
    ├── database.py        # 数据库连接配置（改 MySQL 信息仅改此文件）
    ├── models.py          # 表结构定义
    ├── init_data.py       # 初始化数据脚本（跑一次灌入 12 条商品）
    └── main.py            # FastAPI 接口服务
    ├── main.py             # FastAPI 入口，定义所有接口
    ├── database.py         # 数据库连接配置
    ├── models.py           # 表结构定义
    ├── requirements.txt    # Python 依赖包
    └── init_db.sql         # 建表 SQL + 初始数据（可选）
```

---

## 三、数据库

### 3.1 表结构 — products

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | 自增ID |
| name | VARCHAR(200) | 产品名称 |
| drawing_no | VARCHAR(100) | 图号 |
| model | VARCHAR(200) | 产品型号 |
| price | FLOAT | 未税价格 |
| quantity | INTEGER | 起订量 |
| supplier | VARCHAR(200) | 供应商 |
| description | TEXT | 商品描述 |
| image | VARCHAR(500) | 图片URL |

### 3.2 连接切换

```python
# 本地开发（SQLite，无需安装）
DATABASE_URL = "sqlite:///./data.db"

# 服务器部署（MySQL）
DATABASE_URL = "mysql+pymysql://root:密码@127.0.0.1:3306/sale_system"
```

只改一行连接地址，代码零变动。

### 3.3 MySQL 安装说明

服务器上（Ubuntu）：
```bash
sudo apt install mysql-server
mysql -u root -p
CREATE DATABASE sale_system;
```

---

## 四、API 接口设计

### 4.1 获取商品列表

```
GET /api/products?name=梳齿板&price_min=0&price_max=100&drawing_no=xxx&model=xxx&supplier=xxx&quantity=10
```

参数均为可选，支持模糊匹配。返回 JSON 数组。

### 4.2 Excel 上传筛选

```
POST /api/products/upload-excel
Body: Excel 文件
返回: 提取到的产品名称列表 [{name: "梳齿板"}, ...]
```

---

## 五、筛选逻辑方案

采用 **全量加载 + 前端筛选 + 瀑布流分页**：
- 页面初始化请求一次 `/api/products` 拿全部数据
- 筛选、排序在前端内存完成，即时响应
- 瀑布流增量渲染保持不变
- 适用数据量小（<500条）的场景

---

## 六、前端改动点

1. 删除 `RAW_DATA` 变量
2. 修改 `getProducts()` 函数：
   ```javascript
   function getProducts() {
     return fetch('http://127.0.0.1:8000/api/products')
       .then(r => r.json())
       .then(arr => arr.map(F.normalize));
   }
   ```
3. `init()` 改为异步，等数据加载完再渲染
4. 加 loading 状态

---

## 七、Python 依赖

```
# requirements.txt
fastapi
uvicorn
sqlalchemy
pymysql
```

- fastapi → Web 框架
- uvicorn → 运行服务器
- sqlalchemy → ORM（用 Python 对象操作数据库）
- pymysql → MySQL 驱动

---

## 八、本地启动命令

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

启动后访问 `http://127.0.0.1:8000/docs` 可查看自动生成的 API 文档，直接在页面上调试接口。

---

## 九、服务器部署

```bash
# 上传代码到服务器
# 安装依赖
cd /path/to/backend
pip install -r requirements.txt

# 修改 database.py 中的连接地址为 MySQL

# 后台运行
nohup uvicorn main:app --host 0.0.0.0 --port 8000 &
```

前端 `index.html` 的接口地址改为 `http://公司服务器IP:8000/api/products`。

---

## 十、后续扩展项

- [ ] 管理后台页面（商品 CRUD）
- [ ] 登录/权限
- [ ] 购物车服务端持久化
