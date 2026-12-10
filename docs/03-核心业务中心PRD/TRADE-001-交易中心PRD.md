# **TRADE-001：交易中心 PRD**

阶段三 · 核心业务中心设计

待评审草案

**文档版本：** V1.0\
**所属项目：** 大型电商交易与订单履约系统\
**设计范围：** 交易创建、结算确认、价格校验、经营主体拆分、库存预占、订单创建、交易关闭、异常补偿。

本次正式开始交易中心详细设计。

先明确两个边界：

- DEC-BIZ-001 已正式确认：平台自营 + 第三方多商家。
- DEC-BIZ-002（订单层级）和 DEC-BIZ-003（支付方式）尚未正式关闭。本 PRD 暂按“交易单 + 父订单 + 按经营主体拆分子订单”设计；支付采用独立支付单关联父订单的推荐方案，但不将其标记为最终决策。

## **1. 产品定位与设计目标**

### **1.1 模块定位**

交易中心（Trade Center）是电商系统的统一交易入口，负责将用户的购买意图转化为正式交易。

它是交易流程的业务编排中心，不是商品、库存、订单、支付等数据的最终管理中心。

**交易中心负责**

- 接收和校验下单请求
- 生成交易快照
- 重新计算价格和优惠
- 按经营主体组织订单明细
- 协调库存预占
- 协调订单创建
- 管理交易创建过程和异常补偿

**交易中心不负责**

- 商品信息维护
- 库存数量直接修改
- 订单状态直接修改
- 支付渠道交互
- 退款执行
- 商家结算和财务记账

### **1.2 建设目标**

| 编号          | 目标       | 验收要求              |
| ----------- | -------- | ----------------- |
| TRADE-G-001 | 统一交易入口   | 购物车和立即购买走统一交易流程   |
| TRADE-G-002 | 混合经营主体交易 | 支持自营与多个商家商品一起结算   |
| TRADE-G-003 | 价格准确     | 服务端重新计算价格，金额可追溯   |
| TRADE-G-004 | 库存安全     | 防止超卖，预占可释放        |
| TRADE-G-005 | 订单一致     | 交易与订单关联关系完整       |
| TRADE-G-006 | 请求幂等     | 重复提交不重复创建交易       |
| TRADE-G-007 | 异常可恢复    | 跨模块失败可以重试和补偿      |
| TRADE-G-008 | 全程可追踪    | 交易过程具备统一业务编号和链路追踪 |

### **1.3 非目标**

以下能力不属于交易中心的直接职责：

- 商品发布、审核及商品搜索。
- 购物车商品持久化管理。
- 促销活动配置和优惠券发行。
- 库存实际扣减和实物出入库。
- 支付渠道签约、收款和退款执行。
- 仓库拣货、发货和物流跟踪。
- 商家结算和财务对账。

交易中心可以调用这些模块提供的能力，但不能绕过模块边界直接修改其业务数据。

## **2. 业务参与者与使用场景**

### **2.1 参与者**

| 参与者    | 操作             | 权限范围      |
| ------ | -------------- | --------- |
| 消费者    | 结算、提交订单、查看交易结果 | 当前用户自己的交易 |
| 平台运营   | 查询交易、处理异常      | 授权的平台管理范围 |
| 商家     | 查询本商家交易关联订单    | 当前商家经营范围  |
| 系统任务   | 交易超时、补偿、状态核查   | 系统授权范围    |
| 内部业务模块 | 价格、库存、订单服务调用   | 对应模块接口权限  |

### **2.2 核心业务场景**

**场景 A：单一自营商品下单**

用户购买平台自营商品，交易中心重新计价，预占自营库存，创建自营子订单。

**场景 B：单一商家商品下单**

用户购买商家商品，交易中心校验商家经营状态，预占对应商家库存，创建该商家子订单。

**场景 C：混合经营主体下单**

用户一次购买平台自营商品和多个商家商品，交易中心按经营主体拆分订单。

**场景 D：库存不足**

其中一个商品库存不足，按本 PRD 首期建议采用整笔交易失败策略，释放本次已成功预占的库存。

**场景 E：重复提交**

用户连续点击提交，系统通过幂等键识别重复请求，避免重复创建交易和订单。

**场景 F：跨模块超时**

库存预占成功，但订单创建接口超时。系统不能直接认定订单创建失败，需要查询订单创建结果，避免重复创建。

## **3. 业务总体流程**

### **3.1 标准交易流程**

**① 用户提交结算请求**

购物车 / 立即购买

**② 交易请求校验**

用户身份、幂等键、商品、SKU、数量、地址

**③ 价格与营销重新计算**

商品金额、优惠分摊、运费、应付金额

**④ 经营主体拆分**

平台自营 / 商家 B / 商家 C

**⑤ 库存预占**

按库存所有权、仓库、SKU 批量预占

**⑥ 创建订单**

交易单、父订单、经营主体子订单、订单明细

**⑦ 交易创建成功**

返回父订单号、应付金额及待支付信息

### **3.2 流程执行原则**

必须遵循以下原则：

1. 价格计算必须在服务端完成。
2. 库存预占之前必须完成商品、经营主体及购买资格校验。
3. 订单创建前必须获得有效库存预占结果。
4. 交易中心不得直接修改订单中心的数据表。
5. 跨模块调用必须传递交易编号、幂等键和链路追踪编号。
6. 任何超时都不能直接等同于操作失败。
7. 交易失败后的资源释放必须具备幂等能力。
8. 库存释放成功不代表交易关闭已经完成，必须记录并确认各步骤结果。

### **3.3 交易创建的推荐执行顺序**

| 顺序 | 操作        | 执行方         | 失败处理      |
| -- | --------- | ----------- | --------- |
| 1  | 请求幂等检查    | 交易中心        | 返回已有结果    |
| 2  | 商品及经营主体校验 | 商品中心 / 交易中心 | 终止        |
| 3  | 价格计算      | 定价中心 / 营销中心 | 终止        |
| 4  | 生成交易快照    | 交易中心        | 本地事务回滚    |
| 5  | 库存预占      | 库存中心        | 释放已预占资源   |
| 6  | 创建订单      | 订单中心        | 查询结果或补偿释放 |
| 7  | 更新交易状态    | 交易中心        | 本地重试      |
| 8  | 返回交易结果    | 交易中心        | 查询原交易结果   |

这里有一个关键的工程设计：**第 4 步之后，交易中心应该持久化交易创建任务和快照，再开始执行跨模块操作。** 不能只依靠一次 HTTP 请求的内存状态完成整个交易。

## **4. 功能需求**

### **4.1 交易结算预览**

**功能编号：TRADE-F-001**

用户在正式提交订单前，需要获得服务端计算的结算结果。

输入：

- 用户身份。
- 购物车商品或立即购买商品。
- 商品数量。
- 收货地址。
- 用户选择的优惠券。
- 用户选择的配送方式（如首期支持）。

输出：

- 商品明细。
- 商品价格。
- 商品优惠。
- 订单优惠。
- 运费。
- 应付金额。
- 经营主体分组。
- 库存可用性提示。
- 价格计算版本或结算令牌。

业务规则：

1. 结算预览不创建正式订单。
2. 结算预览不产生正式库存预占。
3. 所有价格以服务端计算结果为准。
4. 不允许客户端直接提交应付金额。
5. 商品失效、价格变化、优惠不可用时必须返回明确提示。
6. 预览结果不是永久有效的价格承诺，正式提交时必须重新校验。

### **4.2 交易提交**

**功能编号：TRADE-F-002**

用户确认结算信息后提交交易。

业务规则：

- 必须登录。
- 必须校验用户交易权限。
- 必须校验商品销售状态。
- 必须校验 SKU 状态和购买数量限制。
- 必须重新计价。
- 必须重新校验优惠资格。
- 必须校验收货地址。
- 必须完成经营主体拆分。
- 必须进行库存预占。
- 必须创建订单。
- 必须记录完整交易快照。

价格发生变化时，首期建议不自动替用户接受新价格，而是返回价格变更结果，让用户重新确认。

### **4.3 经营主体拆分**

**功能编号：TRADE-F-003**

拆分依据是经营主体，而不是简单依据店铺或仓库。

例如：

| SKU   | 店铺      | 经营主体 | 数量 | 单价   |
| ----- | ------- | ---- | -- | ---- |
| SKU-A | 自营旗舰店   | 平台自营 | 1  | ¥200 |
| SKU-B | 商家 B 店铺 | 商家 B | 2  | ¥100 |
| SKU-C | 商家 B 店铺 | 商家 B | 1  | ¥50  |
| SKU-D | 商家 C 店铺 | 商家 C | 1  | ¥150 |

预期结果：

- 平台自营：1 个子订单。
- 商家 B：1 个子订单，包含两条明细。
- 商家 C：1 个子订单。

但需要注意：**经营主体拆单与仓库履约拆分是两件不同的事情。**

同一个经营主体下的商品如果需要从多个仓库发货，应由履约中心进一步拆分履约任务，而不是在交易中心按仓库直接创建多个商家子订单。

### **4.4 库存预占**

**功能编号：TRADE-F-004**

交易中心只发起库存预占请求，不直接更新库存数量。

库存预占请求必须包含：

- 交易编号。
- 预占幂等键。
- SKU 编号。
- 库存所有权主体。
- 预占数量。
- 仓库分配策略。
- 预占有效期。
- 业务来源。

规则：

1. 同一笔交易的同一库存预占操作不能重复生效。
2. 库存不足时必须返回失败明细。
3. 多个 SKU 预占采用可识别的批次或预占组。
4. 部分预占成功、整体预占失败时，必须释放成功部分。
5. 释放操作必须可以重复调用。
6. 库存中心必须记录预占流水。
7. 预占有效期由统一配置控制，不由前端决定。

**首期建议：一笔交易全量预占成功才允许创建订单。** 不采用“缺一个 SKU 仍然下单”的部分成功模式。

### **4.5 订单创建**

**功能编号：TRADE-F-005**

交易中心调用订单中心创建订单。

订单创建请求必须包括：

- 交易编号。
- 用户编号。
- 父订单业务信息。
- 子订单分组信息。
- 订单明细快照。
- 商品价格快照。
- 优惠分摊结果。
- 运费分摊结果。
- 库存预占关联信息。
- 收货地址快照。
- 经营主体信息。

订单中心必须保证创建接口幂等。

如果订单创建请求超时，交易中心必须先按交易编号查询订单创建结果，不能直接重新生成另一笔订单。

### **4.6 交易关闭**

**功能编号：TRADE-F-006**

交易关闭主要由以下情况触发：

- 用户主动取消。
- 订单支付超时。
- 商品或交易被平台风控拦截。
- 交易创建失败。
- 其他经过业务授权的关闭原因。

关闭时需要：

1. 校验交易是否允许关闭。
2. 将交易标记为关闭处理中。
3. 通知订单中心执行订单关闭。
4. 通知库存中心释放未确认扣减的库存预占。
5. 更新交易最终状态。
6. 记录关闭原因、执行结果和操作来源。

特别注意支付成功与关闭请求的并发问题。支付结果的权威判断在支付中心，交易中心不能因为本地订单仍处于待支付就直接释放已被支付成功交易占用的库存。

### **4.7 交易查询**

**功能编号：TRADE-F-007**

支持以下查询：

- 根据交易编号查询。
- 根据父订单编号查询。
- 根据用户查询交易列表。
- 根据交易状态查询。
- 根据时间范围查询。
- 平台管理端按经营主体查询。
- 交易异常记录查询。

商家只能查询自己经营主体关联的交易信息，不允许通过修改请求参数访问其他商家数据。

## **5. 核心数据模型**

交易中心拥有自己的交易数据，不直接拥有订单、库存、支付数据。

### **5.1 核心实体关系**

```
trade_transaction
    │
    ├── trade_item
    │      ├── business_entity_id
    │      ├── shop_id
    │      ├── product_id
    │      ├── sku_id
    │      └── price_snapshot
    │
    ├── trade_business_group
    │      ├── business_entity_id
    │      └── amount_snapshot
    │
    ├── trade_promotion_allocation
    │
    ├── trade_inventory_reservation
    │
    ├── trade_operation_log
    │
    └── trade_compensation_task
```

说明：

- `trade_transaction`：交易主记录。
- `trade_item`：交易商品明细。
- `trade_business_group`：经营主体分组及金额汇总。
- `trade_promotion_allocation`：优惠分摊快照。
- `trade_inventory_reservation`：库存预占关联记录。
- `trade_operation_log`：交易操作日志。
- `trade_compensation_task`：跨模块异常补偿任务。

### **5.2 表结构建议**

以下是逻辑数据模型，不是最终数据库 DDL。最终字段类型、索引和约束应在数据库设计阶段确认。

#### **表一：trade_transaction（交易主表）**

| 字段                    | 类型建议         | 说明        |
| --------------------- | ------------ | --------- |
| id                    | BIGINT       | 主键        |
| trade_no              | VARCHAR(64)  | 交易业务编号，唯一 |
| user_id               | BIGINT       | 用户编号      |
| idempotency_key       | VARCHAR(128) | 用户请求幂等键   |
| request_hash          | VARCHAR(64)  | 请求内容摘要    |
| trade_status          | VARCHAR(32)  | 交易状态      |
| total_product_amount  | BIGINT       | 商品总金额，单位分 |
| total_discount_amount | BIGINT       | 总优惠金额，单位分 |
| total_freight_amount  | BIGINT       | 总运费，单位分   |
| payable_amount        | BIGINT       | 应付金额，单位分  |
| currency              | VARCHAR(8)   | 币种        |
| parent_order_no       | VARCHAR(64)  | 关联父订单号    |
| price_version         | VARCHAR(64)  | 价格计算版本    |
| expire_time           | DATETIME     | 交易过期时间    |
| created_at            | DATETIME     | 创建时间      |
| updated_at            | DATETIME     | 更新时间      |

#### **表二：trade_item（交易明细表）**

| 字段                   | 类型建议         | 说明         |
| -------------------- | ------------ | ---------- |
| id                   | BIGINT       | 主键         |
| trade_no             | VARCHAR(64)  | 交易编号       |
| item_no              | VARCHAR(64)  | 交易明细编号     |
| business_entity_id   | BIGINT       | 经营主体编号     |
| business_entity_type | VARCHAR(32)  | 经营主体类型快照   |
| merchant_id          | BIGINT       | 商家编号，自营可为空 |
| shop_id              | BIGINT       | 店铺编号       |
| product_id           | BIGINT       | 商品编号       |
| sku_id               | BIGINT       | SKU 编号     |
| product_name         | VARCHAR(255) | 商品名称快照     |
| sku_spec_snapshot    | JSON         | SKU 规格快照   |
| quantity             | INT          | 购买数量       |
| unit_price           | BIGINT       | 商品单价，单位分   |
| discount_amount      | BIGINT       | 优惠金额       |
| freight_amount       | BIGINT       | 分摊运费       |
| payable_amount       | BIGINT       | 明细应付金额     |

#### **表三：trade_business_group（交易经营主体分组表）**

| 字段                   | 类型建议        | 说明                   |
| -------------------- | ----------- | -------------------- |
| id                   | BIGINT      | 主键                   |
| trade_no             | VARCHAR(64) | 交易编号                 |
| group_no             | VARCHAR(64) | 分组编号                 |
| business_entity_id   | BIGINT      | 经营主体编号               |
| business_entity_type | VARCHAR(32) | 自营 / 商家              |
| merchant_id          | BIGINT      | 商家编号                 |
| shop_id              | BIGINT      | 店铺编号，存在多店铺时不作为唯一分组依据 |
| product_amount       | BIGINT      | 商品金额                 |
| discount_amount      | BIGINT      | 优惠金额                 |
| freight_amount       | BIGINT      | 运费                   |
| payable_amount       | BIGINT      | 应付金额                 |
| order_no             | VARCHAR(64) | 对应子订单号               |

#### **表四：trade_inventory_reservation（交易库存预占关联表）**

| 字段                 | 类型建议        | 说明      |
| ------------------ | ----------- | ------- |
| id                 | BIGINT      | 主键      |
| trade_no           | VARCHAR(64) | 交易编号    |
| reservation_no     | VARCHAR(64) | 库存预占编号  |
| business_entity_id | BIGINT      | 库存所有权主体 |
| warehouse_id       | BIGINT      | 仓库编号    |
| sku_id             | BIGINT      | SKU 编号  |
| reserved_qty       | INT         | 预占数量    |
| reservation_status | VARCHAR(32) | 预占关联状态  |
| expire_time        | DATETIME    | 预占过期时间  |

#### **表五：trade_compensation_task（交易补偿任务表）**

| 字段              | 类型建议        | 说明     |
| --------------- | ----------- | ------ |
| id              | BIGINT      | 主键     |
| task_no         | VARCHAR(64) | 任务编号   |
| trade_no        | VARCHAR(64) | 交易编号   |
| task_type       | VARCHAR(32) | 补偿类型   |
| target_module   | VARCHAR(32) | 目标模块   |
| task_status     | VARCHAR(32) | 任务状态   |
| retry_count     | INT         | 已重试次数  |
| max_retry_count | INT         | 最大重试次数 |
| next_retry_time | DATETIME    | 下次执行时间 |
| last_error      | TEXT        | 最近失败原因 |
| created_at      | DATETIME    | 创建时间   |
| updated_at      | DATETIME    | 更新时间   |

#### **表六：trade_operation_log（交易操作日志表）**

记录交易创建、价格重算、库存预占、订单创建、取消、关闭、补偿等关键操作。

日志应包含：

- 操作编号。
- 交易编号。
- 操作类型。
- 操作来源。
- 操作前状态。
- 操作后状态。
- 请求摘要。
- 执行结果。
- 操作时间。
- traceId。

### **5.3 数据模型特别约束**

1. 交易主表不冗余存储完整订单状态。
2. 交易明细必须保存商品和价格快照。
3. 交易金额采用整数最小货币单位。
4. 交易业务编号必须唯一。
5. 幂等键必须按用户维度约束唯一性。
6. 请求摘要用于识别同一个幂等键是否被不同内容重复使用。
7. 补偿任务必须持久化，不能只放在 JVM 内存队列中。
8. 交易中心只保存其他模块的业务编号和处理结果，不复制其他模块的权威状态。
9. 经营主体编号必须保存为历史快照，不能在查询历史交易时根据当前商品归属重新推导。

## **6. 交易状态机**

### **6.1 状态定义**

| 状态   | 编码                    | 说明               |
| ---- | --------------------- | ---------------- |
| 创建中  | `CREATING`            | 正在执行交易创建         |
| 待支付  | `WAIT_PAY`            | 交易和订单已创建，等待支付    |
| 关闭中  | `CLOSING`             | 正在执行订单关闭及库存释放    |
| 已关闭  | `CLOSED`              | 交易已完成关闭          |
| 创建失败 | `FAILED`              | 创建失败且没有待执行的资源补偿  |
| 补偿中  | `COMPENSATING`        | 创建或关闭异常，正在恢复     |
| 补偿失败 | `COMPENSATION_FAILED` | 自动补偿失败，等待人工或后续重试 |

### **6.2 状态转换**

\#chatgpt-mermaid-\_r_an7\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(45, 45, 43);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_an7\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_an7\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_an7\_ .error-icon{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-\_r_an7\_ .error-text{fill:rgb(45, 45, 43);stroke:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_an7\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_an7\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_an7\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_an7\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_an7\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_an7\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_an7\_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_an7\_ .marker.cross{stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_an7\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_an7\_ p{margin:0;}#chatgpt-mermaid-\_r_an7\_ defs [id$="-barbEnd"]{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_an7\_ g.stateGroup text{fill:rgb(79, 141, 247);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_an7\_ g.stateGroup text{fill:rgb(45, 45, 43);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_an7\_ g.stateGroup .state-title{font-weight:bolder;fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_an7\_ g.stateGroup rect{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);}#chatgpt-mermaid-\_r_an7\_ g.stateGroup line{stroke:rgba(45, 45, 43, 0.494);stroke-width:1;}#chatgpt-mermaid-\_r_an7\_ .transition{stroke:rgba(45, 45, 43, 0.494);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_an7\_ .stateGroup .composit{fill:transparent;border-bottom:1px;}#chatgpt-mermaid-\_r_an7\_ .stateGroup .alt-composit{fill:#e0e0e0;border-bottom:1px;}#chatgpt-mermaid-\_r_an7\_ .state-note{stroke:rgb(204, 125, 94);fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-\_r_an7\_ .state-note text{fill:rgb(45, 45, 43);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_an7\_ .stateLabel .box{stroke:none;stroke-width:0;fill:rgb(243, 233, 227);opacity:0.5;}#chatgpt-mermaid-\_r_an7\_ .edgeLabel .label rect{fill:rgb(243, 233, 227);opacity:0.5;}#chatgpt-mermaid-\_r_an7\_ .edgeLabel{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-\_r_an7\_ .edgeLabel p{background-color:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_an7\_ .edgeLabel rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_an7\_ .edgeLabel .label text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_an7\_ .label div .edgeLabel{color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_an7\_ .stateLabel text{fill:rgb(45, 45, 43);font-size:10px;font-weight:bold;}#chatgpt-mermaid-\_r_an7\_ .node circle.state-start{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_an7\_ .node .fork-join{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_an7\_ .node circle.state-end{fill:rgb(79, 141, 247);stroke:transparent;stroke-width:1.5;}#chatgpt-mermaid-\_r_an7\_ .end-state-inner{fill:transparent;stroke-width:1.5;}#chatgpt-mermaid-\_r_an7\_ .node rect{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-\_r_an7\_ .node polygon{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-\_r_an7\_ [id$="-barbEnd"]{fill:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_an7\_ .statediagram-cluster rect{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-\_r_an7\_ .cluster-label,#chatgpt-mermaid-\_r_an7\_ .nodeLabel{color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_an7\_ .statediagram-cluster rect.outer{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_an7\_ .statediagram-state .divider{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-\_r_an7\_ .statediagram-state .title-state{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_an7\_ .statediagram-cluster.statediagram-cluster .inner{fill:transparent;}#chatgpt-mermaid-\_r_an7\_ .statediagram-cluster.statediagram-cluster-alt .inner{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-\_r_an7\_ .statediagram-cluster .inner{rx:0;ry:0;}#chatgpt-mermaid-\_r_an7\_ .statediagram-state rect.basic{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_an7\_ .statediagram-state rect.divider{stroke-dasharray:10,10;fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-\_r_an7\_ .note-edge{stroke-dasharray:5;}#chatgpt-mermaid-\_r_an7\_ .statediagram-note rect{fill:rgba(250, 250, 248, 0.96);stroke:rgb(204, 125, 94);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-\_r_an7\_ .statediagram-note rect{fill:rgba(250, 250, 248, 0.96);stroke:rgb(204, 125, 94);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-\_r_an7\_ .statediagram-note text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_an7\_ .statediagram-note .nodeLabel{color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_an7\_ .statediagram .edgeLabel{color:red;}#chatgpt-mermaid-\_r_an7\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_an7\_ [id$="-dependencyEnd"]{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);stroke-width:1;}#chatgpt-mermaid-\_r_an7\_ .statediagramTitleText{text-anchor:middle;font-size:18px;fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_an7\_ [data-look="neo"].statediagram-cluster rect{fill:rgb(243, 233, 227);stroke:url(#chatgpt-mermaid-\_r_an7\_-gradient);stroke-width:1;}#chatgpt-mermaid-\_r_an7\_ [data-look="neo"].statediagram-cluster rect.outer{rx:5px;ry:5px;filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_an7\_ .node .neo-node{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-\_r_an7\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_an7\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_an7\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_an7\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_an7\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_an7\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_an7\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_an7\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_an7\_ [data-look="neo"].node .neo-line path{stroke:rgb(79, 141, 247);filter:none;}#chatgpt-mermaid-\_r_an7\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_an7\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_an7\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_an7\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_an7\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_an7\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_an7\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_an7\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}CREATINGWAIT_PAYCOMPENSATINGFAILEDCOMPENSATION_FAILEDCLOSINGCLOSED库存预占和订单创建成功中间步骤失败且需恢复失败且无需补偿补偿成功超出自动重试策略人工重试用户取消或超时订单关闭且库存释放确认关闭过程异常关闭补偿成功

这里的状态机只是交易中心自身的状态机。支付状态、订单状态、库存预占状态必须分别维护。

### **6.3 状态转换约束**

- `CREATING` 不允许被直接改成 `WAIT_PAY`，必须确认库存预占和订单创建成功。
- `WAIT_PAY` 不允许直接跳到 `CLOSED`，需要执行关闭流程。
- `CLOSING` 不能因为接口超时就判定关闭失败。
- `COMPENSATION_FAILED` 不能直接删除任务。
- `CLOSED` 不允许通过普通接口恢复成 `WAIT_PAY`。
- 支付成功和交易关闭发生并发时，必须通过支付事实查询和统一的订单/库存处理规则解决冲突。

**重要设计点：** `FAILED` 和 `COMPENSATION_FAILED` 不能混为一谈。前者表示交易创建失败且资源状态已明确；后者表示系统仍无法确认某些跨模块操作是否完成。

## **7. 接口设计**

以下接口按内部 REST API 形式定义，实际采用 Spring Boot 模块间调用时，也可以通过应用服务接口实现，不要求每个模块必须独立部署。

### **7.1 交易结算预览**

`POST /api/v1/trades/preview`

请求示例：

```
{
  "items": [
    {
      "skuId": 10001,
      "quantity": 1
    },
    {
      "skuId": 20001,
      "quantity": 2
    }
  ],
  "addressId": 30001,
  "couponIds": [
    40001
  ]
}
```

响应示例：

```
{
  "previewToken": "PREVIEW_xxx",
  "currency": "CNY",
  "totalProductAmount": 40000,
  "totalDiscountAmount": 3000,
  "totalFreightAmount": 1300,
  "payableAmount": 38300,
  "groups": [
    {
      "businessEntityType": "PLATFORM_SELF",
      "productAmount": 20000,
      "payableAmount": 18500
    },
    {
      "businessEntityType": "MERCHANT",
      "productAmount": 20000,
      "payableAmount": 19800
    }
  ]
}
```

以上为接口结构示例，金额仅用于说明数据组织方式。

### **7.2 提交交易**

`POST /api/v1/trades`

请求头：

```
Idempotency-Key: 业务幂等键
```

请求示例：

```
{
  "previewToken": "PREVIEW_xxx",
  "addressId": 30001,
  "remark": "请尽量工作日送达"
}
```

响应示例：

```
{
  "tradeNo": "T20261210000001",
  "tradeStatus": "WAIT_PAY",
  "parentOrderNo": "P20261210000001",
  "payableAmount": 38300,
  "currency": "CNY"
}
```

如果交易还在处理中，接口可以返回明确的处理中结果和交易编号，客户端再查询交易状态，不应因为一次 HTTP 超时就重复生成新交易。

### **7.3 查询交易**

`GET /api/v1/trades/{tradeNo}`

返回：

- 交易编号。
- 交易状态。
- 商品明细。
- 经营主体分组。
- 金额汇总。
- 父订单编号。
- 创建时间。
- 交易过期时间。

### **7.4 取消交易**

`POST /api/v1/trades/{tradeNo}/cancel`

请求：

```
{
  "reason": "USER_CANCEL",
  "remark": "用户主动取消"
}
```

取消请求必须执行权限检查和状态检查，并进入可追踪的关闭流程。

### **7.5 内部模块接口**

| 接口       | 调用方  | 用途        |
| -------- | ---- | --------- |
| 商品可售校验   | 交易中心 | 校验商品和 SKU |
| 价格计算     | 交易中心 | 重新计价      |
| 营销试算     | 交易中心 | 计算优惠和分摊   |
| 库存批量预占   | 交易中心 | 预占库存      |
| 库存预占查询   | 交易中心 | 核对预占结果    |
| 库存释放     | 交易中心 | 释放库存      |
| 订单创建     | 交易中心 | 创建父订单和子订单 |
| 订单创建结果查询 | 交易中心 | 处理调用超时    |
| 订单关闭     | 交易中心 | 取消或关闭订单   |

所有内部接口必须有明确的请求编号、幂等语义、超时设置和错误码约定。

## **8. 分布式事务与异常补偿设计**

这是交易中心最重要的技术设计之一。

交易创建涉及交易、库存、订单等多个业务模块，不能依赖单个 MySQL 本地事务完成所有操作。

### **8.1 采用 Saga 编排模式**

建议交易中心作为 Saga 编排者，持久化每个步骤的执行状态，通过正向操作和补偿操作保证最终一致性。

\#chatgpt-mermaid-\_r_aob\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(45, 45, 43);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_aob\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_aob\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_aob\_ .error-icon{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-\_r_aob\_ .error-text{fill:rgb(45, 45, 43);stroke:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aob\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_aob\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_aob\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_aob\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_aob\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_aob\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_aob\_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_aob\_ .marker.cross{stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_aob\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_aob\_ p{margin:0;}#chatgpt-mermaid-\_r_aob\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aob\_ .cluster-label text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aob\_ .cluster-label span{color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aob\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_aob\_ .label text,#chatgpt-mermaid-\_r_aob\_ span{fill:rgb(45, 45, 43);color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aob\_ .node rect,#chatgpt-mermaid-\_r_aob\_ .node circle,#chatgpt-mermaid-\_r_aob\_ .node ellipse,#chatgpt-mermaid-\_r_aob\_ .node polygon,#chatgpt-mermaid-\_r_aob\_ .node path{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-\_r_aob\_ .rough-node .label text,#chatgpt-mermaid-\_r_aob\_ .node .label text,#chatgpt-mermaid-\_r_aob\_ .image-shape .label,#chatgpt-mermaid-\_r_aob\_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-\_r_aob\_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-\_r_aob\_ .rough-node .label,#chatgpt-mermaid-\_r_aob\_ .node .label,#chatgpt-mermaid-\_r_aob\_ .image-shape .label,#chatgpt-mermaid-\_r_aob\_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-\_r_aob\_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_aob\_ .root .anchor path{fill:rgba(45, 45, 43, 0.494)!important;stroke-width:0;stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_aob\_ .arrowheadPath{fill:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_aob\_ .edgePath .path{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;}#chatgpt-mermaid-\_r_aob\_ .flowchart-link{stroke:rgba(45, 45, 43, 0.494);fill:none;}#chatgpt-mermaid-\_r_aob\_ .edgeLabel{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-\_r_aob\_ .edgeLabel p{background-color:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_aob\_ .edgeLabel rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_aob\_ .labelBkg{background-color:rgba(249, 249, 247, 0.5);}#chatgpt-mermaid-\_r_aob\_ .cluster rect{fill:rgba(250, 250, 248, 0.96);stroke:rgba(45, 45, 43, 0.08);stroke-width:1px;}#chatgpt-mermaid-\_r_aob\_ .cluster text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aob\_ .cluster span{color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aob\_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgba(250, 250, 248, 0.96);border:1px solid rgba(45, 45, 43, 0.08);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-\_r_aob\_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aob\_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-\_r_aob\_ .icon-shape,#chatgpt-mermaid-\_r_aob\_ .image-shape{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-\_r_aob\_ .icon-shape p,#chatgpt-mermaid-\_r_aob\_ .image-shape p{background-color:rgb(249, 249, 247);padding:2px;}#chatgpt-mermaid-\_r_aob\_ .icon-shape .label rect,#chatgpt-mermaid-\_r_aob\_ .image-shape .label rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_aob\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_aob\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_aob\_ .node .neo-node{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-\_r_aob\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_aob\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_aob\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_aob\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aob\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_aob\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_aob\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_aob\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aob\_ [data-look="neo"].node .neo-line path{stroke:rgb(79, 141, 247);filter:none;}#chatgpt-mermaid-\_r_aob\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_aob\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aob\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_aob\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_aob\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aob\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_aob\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aob\_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(204, 125, 94);}#chatgpt-mermaid-\_r_aob\_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(204, 125, 94);}#chatgpt-mermaid-\_r_aob\_ .node tspan[font-weight="normal"],#chatgpt-mermaid-\_r_aob\_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-\_r_aob\_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(249, 249, 247);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-\_r_aob\_ .node rect,#chatgpt-mermaid-\_r_aob\_ .node circle,#chatgpt-mermaid-\_r_aob\_ .node ellipse,#chatgpt-mermaid-\_r_aob\_ .node polygon,#chatgpt-mermaid-\_r_aob\_ .node path{fill:rgb(243, 233, 227);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_aob\_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-\_r_aob\_ .mermaid-decision .label-container{fill:rgb(249, 249, 247);stroke:rgb(79, 141, 247);stroke-dasharray:2,2;}#chatgpt-mermaid-\_r_aob\_ .edgePaths .flowchart-link{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-\_r_aob\_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_aob\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}创建交易记录价格重新校验库存预占创建订单交易更新为待支付交易创建完成交易创建失败查询订单创建结果释放库存预占进入补偿任务确认释放结果失败失败或超时已创建确认未创建结果未知

### **8.2 正向操作与补偿操作**

| 正向操作   | 补偿操作           | 责任模块 |
| ------ | -------------- | ---- |
| 创建交易   | 标记交易失败         | 交易中心 |
| 价格确认   | 重新计算或终止交易      | 定价中心 |
| 库存预占   | 库存释放           | 库存中心 |
| 订单创建   | 订单关闭（仅符合关闭条件时） | 订单中心 |
| 更新交易状态 | 状态核对与修复        | 交易中心 |

补偿不是简单删除已经创建的数据。所有操作都必须保留业务记录。

### **8.3 关键异常场景**

| 场景          | 处理方式               |
| ----------- | ------------------ |
| 交易创建后价格服务超时 | 查询价格计算结果或终止创建      |
| 库存预占成功但响应超时 | 按预占幂等键查询原预占结果      |
| 库存部分成功      | 释放已成功预占的部分         |
| 订单创建成功但响应超时 | 按交易编号查询订单创建结果      |
| 订单创建失败      | 释放库存预占             |
| 库存释放接口超时    | 查询释放结果，不盲目重复产生新预占  |
| 交易状态更新失败    | 本地事务重试或补偿任务修复      |
| 交易关闭与支付成功并发 | 查询支付权威结果，按统一并发规则处理 |

### **8.4 交易超时与补偿任务**

建议补偿任务支持：

- 自动重试。
- 指数退避。
- 最大重试次数。
- 下次执行时间。
- 错误原因记录。
- 人工重试。
- 人工终止（必须经过授权）。
- 补偿任务查询。
- 补偿结果审计。

首期可以采用数据库任务表 + 定时扫描实现，不必一开始引入复杂工作流引擎。

但必须避免多个任务执行节点同时处理同一补偿任务，可以通过数据库条件更新、租约或行锁实现任务领取。

### **8.5 幂等设计**

至少建立以下幂等约束：

| 操作     | 幂等依据                                   |
| ------ | -------------------------------------- |
| 用户提交交易 | user_id + idempotency_key              |
| 库存预占   | reservation_idempotency_key            |
| 库存释放   | reservation_no + release_operation_key |
| 创建订单   | trade_no                               |
| 关闭订单   | order_no + close_operation_key         |
| 补偿任务   | trade_no + task_type + operation_key   |

相同幂等键再次提交时：

- 请求内容相同：返回原处理结果或当前处理状态。
- 请求内容不同：返回幂等冲突错误。
- 原操作仍在处理中：返回处理中，不启动第二次业务执行。

不能仅依赖 Redis 的短期键值防止重复下单。数据库唯一约束必须作为最终幂等保障。

## **9. 并发控制与安全设计**

### **9.1 并发场景**

| 并发问题           | 解决方案                  |
| -------------- | --------------------- |
| 用户连续提交         | 幂等键 + 数据库唯一约束         |
| 两个请求同时购买最后一件商品 | 库存中心原子预占              |
| 价格预览后商品涨价      | 正式提交重新计价              |
| 两个终端同时提交同一购物车  | 交易幂等与购物车版本校验          |
| 用户取消与支付回调并发    | 支付事实核对 + 订单状态约束       |
| 多个补偿节点处理同一任务   | 任务领取锁和状态条件更新          |
| 同一交易重复创建订单     | 订单中心以 trade_no 建立唯一约束 |

### **9.2 权限控制**

- 消费者只能操作自己的交易。
- 商家只能查询其经营主体关联的交易。
- 平台运营人员根据 RBAC 和数据权限查询。
- 平台自营业务人员只能访问授权的自营经营数据。
- 系统任务使用独立服务身份。
- 内部模块调用需要服务身份认证。

所有用户身份必须从服务端认证上下文获取，不能信任请求体中传入的 `userId`、`merchantId` 或 `businessEntityId`。

### **9.3 数据安全**

1. 收货地址等个人信息需要最小化访问。
2. 交易日志不记录支付密钥、密码等敏感信息。
3. 接口必须进行参数校验。
4. 交易查询必须进行数据权限校验。
5. 内部调用必须有授权及调用方身份。
6. 关键金额变更和人工补偿必须审计。
7. 交易请求摘要不能代替完整的业务参数校验。

## **10. 性能与可用性要求**

以下为首期建议验收目标，属于待压测确认的工程目标，不是现有系统性能承诺。

| 指标         | 建议目标            |
| ---------- | --------------- |
| 交易预览接口 P95 | ≤ 500ms         |
| 交易提交接口 P95 | ≤ 1.5s          |
| 普通交易查询 P95 | ≤ 300ms         |
| 交易创建成功率    | ≥ 99.9%（排除业务拒绝） |
| 幂等保障       | 不因重复请求创建重复交易    |
| 补偿任务       | 支持自动重试及失败告警     |
| 数据一致性      | 跨模块最终一致         |
| 可追踪性       | 每笔交易具备 traceId  |

说明：

- 下单性能受价格、营销、库存、订单服务共同影响。
- 交易提交接口的 P95 必须在约定的压测环境、商品数量和并发量下验证。
- 如果采用同步编排，接口超时不能简单中断后台交易流程。
- 高并发场景下应使用持久化任务状态，而不是无限延长 HTTP 请求等待。

## **11. 交易事件设计**

交易中心需要发布和消费业务事件。

### **11.1 发布事件**

| 事件编号          | 事件名称                     | 触发条件   |
| ------------- | ------------------------ | ------ |
| TRADE-EVT-001 | TradeCreated             | 交易创建成功 |
| TRADE-EVT-002 | TradeCreateFailed        | 交易创建失败 |
| TRADE-EVT-003 | TradeClosed              | 交易关闭完成 |
| TRADE-EVT-004 | TradeCompensationStarted | 开始补偿   |
| TRADE-EVT-005 | TradeCompensationFailed  | 补偿失败   |

### **11.2 消费事件**

| 事件               | 来源   | 处理用途     |
| ---------------- | ---- | -------- |
| PaymentSucceeded | 支付中心 | 交易支付结果同步 |
| PaymentFailed    | 支付中心 | 支付失败处理   |
| PaymentClosed    | 支付中心 | 支付关闭处理   |
| OrderCreated     | 订单中心 | 订单创建结果确认 |
| OrderClosed      | 订单中心 | 交易关闭流程确认 |

### **11.3 统一事件结构**

```
{
  "eventId": "EVT20261210000001",
  "eventType": "TradeCreated",
  "eventVersion": 1,
  "aggregateType": "TRADE",
  "aggregateId": "T20261210000001",
  "occurredAt": "2026-12-10T14:00:00+08:00",
  "traceId": "TRACE_xxx",
  "payload": {
    "tradeNo": "T20261210000001",
    "parentOrderNo": "P20261210000001",
    "userId": 10001,
    "payableAmount": 38300
  }
}
```

事件只能在事实已经持久化后发布。

建议使用 Outbox 模式：

1. 本地业务事务写入交易数据。
2. 同一事务写入 Outbox 事件记录。
3. 后台任务投递 RocketMQ。
4. 投递成功后更新 Outbox 状态。
5. 消费方根据 eventId 幂等消费。

## **12. 错误码规范**

| 错误码        | 错误名称      | 处理建议     |
| ---------- | --------- | -------- |
| TRADE_1001 | 商品不可销售    | 用户修改商品   |
| TRADE_1002 | SKU 不存在   | 刷新商品信息   |
| TRADE_1003 | 购买数量超限    | 调整数量     |
| TRADE_1004 | 商品价格已变化   | 重新确认价格   |
| TRADE_1005 | 优惠不可用     | 重新选择优惠   |
| TRADE_1006 | 库存不足      | 调整购买数量   |
| TRADE_1007 | 经营主体不可用   | 停止交易     |
| TRADE_1008 | 收货地址无效    | 修改地址     |
| TRADE_1009 | 幂等键冲突     | 检查请求内容   |
| TRADE_1010 | 交易正在处理中   | 查询原交易    |
| TRADE_1011 | 交易已关闭     | 不允许继续支付  |
| TRADE_1012 | 订单创建异常    | 查询交易处理结果 |
| TRADE_1013 | 库存释放异常    | 后台补偿     |
| TRADE_1014 | 交易状态不允许操作 | 刷新交易状态   |

错误响应统一包含：

- 业务错误码。
- 错误描述。
- 是否可重试。
- 交易编号（如果已经生成）。
- traceId。

不要把数据库异常、堆栈信息或内部服务地址直接返回给客户端。

## **13. 验收标准**

### **13.1 功能验收**

| 编号           | 验收场景         | 预期结果            |
| ------------ | ------------ | --------------- |
| TRADE-AT-001 | 自营商品下单       | 成功创建自营子订单       |
| TRADE-AT-002 | 单商家商品下单      | 成功创建商家子订单       |
| TRADE-AT-003 | 多商家商品下单      | 按经营主体拆分子订单      |
| TRADE-AT-004 | 自营 + 多商家混合下单 | 创建一个交易和对应的多个子订单 |
| TRADE-AT-005 | 商品价格变化       | 返回最新价格，要求重新确认   |
| TRADE-AT-006 | 优惠券不可用       | 返回优惠失效信息        |
| TRADE-AT-007 | SKU 库存不足     | 交易失败，不产生有效订单    |
| TRADE-AT-008 | 部分预占成功       | 释放已经成功预占的库存     |
| TRADE-AT-009 | 重复提交         | 不创建重复交易         |
| TRADE-AT-010 | 订单创建超时       | 查询原订单结果，不重复创建   |
| TRADE-AT-011 | 库存释放超时       | 通过补偿任务核实和恢复     |
| TRADE-AT-012 | 用户取消交易       | 完成订单关闭和库存释放     |
| TRADE-AT-013 | 支付与取消并发      | 不产生错误释放或错误关闭    |
| TRADE-AT-014 | 商家越权查询       | 拒绝访问其他商家交易      |
| TRADE-AT-015 | 补偿节点重复执行     | 不产生重复业务操作       |

### **13.2 技术验收**

- 交易幂等机制通过并发测试。
- 库存预占异常场景通过测试。
- 订单创建超时恢复通过测试。
- 补偿任务支持自动重试。
- 交易状态转换具备合法性校验。
- Outbox 事件能够可靠投递。
- 交易金额汇总和优惠分摊一致。
- 商家数据隔离通过安全测试。
- 交易全链路可以通过 traceId 查询。

## **14. 待确认决策**

本 PRD 中有一些推荐方案，但还不能直接作为正式冻结的业务决策。

| 决策编号          | 决策内容       | 推荐方案              |
| ------------- | ---------- | ----------------- |
| DEC-TRADE-001 | 交易拆单依据     | 按经营主体拆分           |
| DEC-TRADE-002 | 混合商品库存预占策略 | 全量成功才创建订单         |
| DEC-TRADE-003 | 价格变化处理     | 必须用户重新确认          |
| DEC-TRADE-004 | 交易超时时间     | 首期默认 30 分钟为可配置值（DEC-BIZ-006 `CONFIRMED`，非 CLOSED；不硬编码），阶段 E 已关闭 |
| DEC-TRADE-005 | 交易补偿方式     | Saga 编排 + 持久化补偿任务 |
| DEC-TRADE-006 | 交易事件可靠性    | Outbox + RocketMQ |
| DEC-TRADE-007 | 库存预占有效期    | 与订单支付超时统一配置（DEC-BIZ-006 已 `CONFIRMED`，非 CLOSED）；释放前须核实支付权威结果 |
| DEC-TRADE-008 | 交易提交方式     | 同步编排，持久化状态，超时可查询  |

### **需要特别处理的三个问题**

**问题一：一个父订单是否只允许一个支付单？**

推荐首期一个父订单对应一个支付单，支付单汇总所有经营主体子订单应付金额。但支付渠道是否支持后续拆分退款、分账，需要支付中心进一步确认。

**问题二：混合购物时是否允许部分商家缺货仍然下单？**

推荐首期整笔交易失败。后续如果需要提升转化率，再增加用户主动选择部分商品下单的能力。

**问题三：优惠券如何分摊到各经营主体？**

必须确定平台优惠、商家优惠、商品优惠和跨店优惠的承担方及分摊规则，否则后续退款和结算金额会出现账务问题。

## **15. TRADE-001 文档完成情况**

## **交易中心 PRD V1.0**

设计章节

15 项已覆盖

产品定位与目标

业务参与者和场景

交易总体流程

功能需求

核心数据模型

交易状态机

接口设计

Saga 与异常补偿

并发与安全

性能与可用性

交易事件

错误码

验收标准

待确认决策

文档状态

**当前状态：设计草案已完成，等待业务决策评审及与订单、库存、支付中心的交叉核查。** 尚未同步写入项目文件，也未完成数据库 DDL 和接口代码实现。

## **16. 下一步：ORDER-001 订单中心 PRD**

交易中心确定后，下一份文档应该是订单中心，而不是立即进入数据库建表。

订单中心需要重点解决：

1. 交易单、父订单、子订单、订单明细之间的实体关系。
2. 平台自营订单与第三方商家订单的隔离。
3. 父订单与子订单状态如何汇总。
4. 订单支付、取消、超时、完成状态机。
5. 一个子订单对应多个履约单。
6. 部分发货、部分签收、部分退款。
7. 订单金额、优惠分摊、运费及退款金额快照。
8. 订单与库存、支付、履约、售后的事件协作。

**建议下一步直接生成&#x20;**`ORDER-001-订单中心PRD.md`**，并重点攻克父子订单状态机与部分履约规则。**



