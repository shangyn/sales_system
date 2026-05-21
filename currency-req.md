# 双币种功能需求文档

## 一、需求概述

价格支持两个币种：**境外人民币 (RMB)** 和 **美金 (USD)**。每个产品每种币种有 6 档价格。首页筛选区加币种下拉框，弹窗展示 6 档价格，购物车支持币种切换且价格按同位置转换。不涉及汇率换算，两个币种价格独立。

---

## 二、数据结构设计

### 2.1 价格数组 — 6 档固定标签

| 索引 | 标签名 |
|------|--------|
| 0 | 工厂价-1 |
| 1 | 工厂价-2 |
| 2 | 公司价-1 |
| 3 | 公司价-2 |
| 4 | 市场价-1 |
| 5 | 市场价-2 |

### 2.2 数据格式 — `prices` 按币种 key 分组

```json
{
  "prices": {
    "RMB": [
      { "label": "工厂价-1", "value": 45 },
      { "label": "工厂价-2", "value": 50 },
      { "label": "公司价-1", "value": 53 },
      { "label": "公司价-2", "value": 58 },
      { "label": "市场价-1", "value": 60 },
      { "label": "市场价-2", "value": 68 }
    ],
    "USD": [
      { "label": "工厂价-1", "value": 6 },
      { "label": "工厂价-2", "value": 7 },
      { "label": "公司价-1", "value": 8 },
      { "label": "公司价-2", "value": 9 },
      { "label": "市场价-1", "value": 10 },
      { "label": "市场价-2", "value": 12 }
    ]
  }
}
```

- `prices` 字段名不变，schema 改动最小
- 通过 `prices[currentCurrency]` 一行取当前币种价格数组
- 同 index 在不同币种间切换

### 2.3 购物车存储结构

**现状**：每项存 `selectedPriceLabel` + `selectedPrice`

**改为**：每项存 `selectedPriceIndex`（0~5），价格从 `prices[currency][index]` 实时计算。

```json
{
  "id": 1,
  "name": "梳齿板",
  "drawingNo": "GPPS0046D002",
  "quantity": 2,
  "selectedPriceIndex": 0,
  "prices": { "RMB": [...], "USD": [...] }
}
```

切换币种时，同 index 自动对应。如 index=0 "工厂价-1" RMB ¥45 → USD $6。

### 2.4 币种全局状态

localStorage key：`sale_currency`，值 `"USD"` | `"RMB"`，默认 `"USD"`。

### 2.5 币种常量

```js
var CURRENCY = {
  USD: { symbol: '$', label: '美金 USD' },
  RMB: { symbol: '¥', label: '境外人民币 RMB' }
};
```

---

## 三、首页 (index.html) 改动明细

### 3.1 筛选区 — 新增币种下拉框

- 位置：filter-grid **最后一项**
- 类型：`<select>`，两个选项
- 默认值：从 localStorage 读取，无值则默认 USD
- 不属于 PRODUCT_SCHEMA.fields，直接写在 renderFilters() 中

### 3.2 数据结构改动

**RAW_DATA**：12 条数据，prices 改为 `{ RMB: [...6项], USD: [...6项] }`，两个币种各自编造不同的价格值。

**PRODUCT_SCHEMA normalize()**：
- `prices` 的 `defaultVal` 改为 `{ RMB: [], USD: [] }`
- 兼容旧格式检测：如果 val 是数组，自动包装为 `{ RMB: val, USD: [] }`

### 3.3 卡片价格渲染

- 取 `prices[currentCurrency]` 数组
- 找最小值
- 前面拼币种符号：`$ 6 起` 或 `¥ 45 起`

### 3.4 弹窗价格展示

- 展示 6 个 **radio**，对应当前币种的 6 档价格
- 弹窗标题标注币种，如 "价格方案 (USD)"
- 无额外币种切换，直接沿用筛选区币种

### 3.5 加入购物车逻辑

- **卡片直接加**（`addToCartFromCard`）：取当前币种最低价对应的 index → `selectedPriceIndex`
- **弹窗加**（`modalAddCart`）：取 radio 选中的 index → `selectedPriceIndex`
- 购物车项存 `selectedPriceIndex` + 完整 `prices`（两个币种都存）

### 3.6 币种同步

- 筛选区切换币种 → 写入 `localStorage.sale_currency` → 重新渲染卡片
- 页面加载时从 localStorage 读取
- 监听 `storage` 事件，购物车页面改币种后同步更新

---

## 四、购物车 (cart.html) 改动明细

### 4.1 新增币种切换控件

- 位置：page-header 区域，header-actions 旁边
- 类型：下拉框
- 初始化：从 localStorage 读取
- 切换效果：
  1. 更新 `localStorage.sale_currency`
  2. 所有商品按 `selectedPriceIndex` 在同一 index 取新币种价格
  3. 重新渲染购物车

### 4.2 清空购物车 — **保留当前币种**，不重置

### 4.3 价格下拉框

- 展示当前币种的 6 个选项（非 3 个）
- option 格式：`工厂价-1: $6` / `工厂价-1: ¥45`
- 选中项 = `selectedPriceIndex` 对应的选项

### 4.4 小计 & 合计

- 单价：`prices[currentCurrency][selectedPriceIndex].value`
- 小计 = 单价 × 数量
- 合计 = 所有行小计之和，前拼币种符号

### 4.5 formatPrice 改动

```js
function formatPrice(price, currency) {
  var sym = currency === 'USD' ? '$' : '¥';
  return sym + Number(price).toFixed(2);
}
```

### 4.6 旧购物车数据兼容

渲染时检查购物车项：若 `selectedPriceIndex === undefined`（旧数据），尝试从 `selectedPriceLabel` 匹配 6 标签之一，匹配不到默认 index=0。

---

## 五、后端影响

| 文件 | 改动 |
|------|------|
| models.py | `prices` 字段类型不变 (`JSON`)，仅存储内容结构变化 |
| main.py | `as_dict()` 无需改 |
| init_data.py | 更新价格结构（mock 阶段暂缓） |

---

## 六、改动量评估

| 模块 | 改动内容 | 预估行数 | 复杂度 |
|------|----------|----------|--------|
| RAW_DATA | 12条数据 × 2币种 × 6价格 | ~200行 | 机械 |
| normalize() | 价格默认值 + 兼容逻辑 | ~10行 | 低 |
| renderFilters() | 币种下拉框 | ~10行 | 低 |
| 卡片渲染 | 币种符号 + 取对应数组 | ~5行 | 低 |
| 弹窗渲染 | 3→6 radio + 币种标注 | ~10行 | 低 |
| addToCart | 改存 index | ~8行 | 低 |
| 币种状态管理 | 读写 localStorage + 监听 | ~20行 | 低 |
| cart.html 币种切换 | 控件 + 切换逻辑 | ~30行 | 中 |
| cart.html 价格渲染 | 6选项 + formatPrice | ~15行 | 低 |
| cart.html 旧数据兼容 | 兼容检测 | ~10行 | 低 |
| **合计** | | **~320行** | **低-中** |

两个 HTML 文件改动，无架构性变动，核心就是 prices 结构从一维数组变成 `{RMB:[], USD:[]}` 二维对象。

---

## 七、实施步骤

1. 改 `index.html`：RAW_DATA → normalize → 筛选币种下拉 → 卡片 → 弹窗 → addToCart
2. 改 `cart.html`：币种切换 → 价格渲染 → formatPrice → 兼容旧数据
3. 后续对接后端时更新 `init_data.py`
