# 核心实体关系（CORE-ENTITY-RELATIONSHIPS）

状态：规划中（尚未编写）。依赖：DECISION-RECORDS.md、TRADE-001、ORDER-001。

计划内容：
- 平台 / 平台自营经营主体 / 第三方商家 / 店铺 / 仓储组织 / 物流服务商的实体边界。
- 商品基础档案（SPU/SKU）与经营商品（seller_product / seller_product_sku / shop_product）的关系。
- 库存所有权实体与仓库实体的分离关系。
- 交易单 → 父订单 → 经营主体子订单 → 订单明细 → 履约单 → 包裹/运单链路。
- 售后单 → 退款单 → 资金分摊 → 结算单链路。

目标：作为后续数据库表设计与 Java 领域模型的共同依据，避免在 DDL 中隐式定义归属。
