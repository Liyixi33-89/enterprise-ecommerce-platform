# INVENTORY-001：库存中心 PRD

阶段三 · 核心业务中心设计 · 待评审草案

文档版本：V1.0 · 2026-12-10

所属项目：大型电商交易与订单履约系统

模块名称：库存中心（Inventory Center）

上游模块：交易中心、订单中心

下游模块：履约中心、售后中心、财务/结算中心

核心经营模式：平台自营 + 第三方多商家

## 0. 设计边界与最高优先级冲突

本 PRD 依据 DEC-BIZ-001（混合经营）、TRADE-001、ORDER-001 评审草案编写，并沿用基线约束：Java 后端是库存权威，MySQL 条件更新是防超卖的最终保障，Redis 与消息队列不能替代数据库原子约束。

### 0.1 P0 冲突：库存公式必须修正

ORDER-001 第十四章给出的公式为：

```
可售库存 = 实物库存 - 已预占库存 - 不可售库存
```

该公式**未计入已支付待出库的占用**，会产生两个严重错误：

| 步骤 | 按该公式的结果 | 正确结果 |
|---|---|---|
| 初始 | 实物 100，预占 0，可售 100 | 同左 |
| 下单预占 2 | 实物 100，预占 2，可售 98 | 同左 |
| 支付确认 | 预占 0，可售回补到 100 → **已售商品重新可售** | 占用转 allocated，可售仍为 98 |
| 仓库出库 | 再减实物 → **实物被扣两次** | allocated→shipped，实物减 2，累计出库 +2 |

本 PRD 采用可防止双扣与超卖的口径：

```
总库存 total = 可售 available + 预占 reserved + 已支付待出库 allocated + 锁定 locked
可售 available = 总库存 total - 预占 reserved - 已支付待出库 allocated - 锁定 locked
```

`sold_stock` 是累计出库统计，不参与当前库存公式。**此项列为 DEC-INV-001，P0，必须在 DDL 前正式关闭**。

### 0.2 其他 OPEN 项

| 编号 | 事项 | 状态 |
|---|---|---|
| DEC-BIZ-005 | 支付确认扣减时点 | `CONFIRMED`（非 CLOSED）：支付转 `allocated`、出库减 `total`；阶段 E 已关闭 |
| DEC-INV-002 | TRADE-001 的 Saga 编排 vs 同库订单/库存/券一事务 | OPEN，需交叉评审 |
| DEC-INV-003 | 单行拆多仓/多履约单的库存分配粒度 | OPEN，依赖 DEC-BIZ-011 |
| DEC-INV-004 | 库存预占有效期与支付超时配置 | OPEN，依赖 DEC-BIZ-006 |
| DEC-INV-005 | 寄售/第三方仓代管的库存归属规则 | OPEN，需合同与结算规则输入 |

## 1. 模块定位与建设目标

### 1.1 定位

库存中心是所有库存数量与库存流水的唯一权威。它负责库存所有权的隔离、仓库维度的库存账本、预占/确认/释放/出库的原子转换、库存流水与一致性核对。

库存中心不负责订单生命周期、支付结果判定、仓库拣货作业、物流轨迹或商家结算。

### 1.2 建设目标

| 编号 | 目标 | 验收要求 |
|---|---|---|
| INV-G-001 | 所有权隔离 | 自营与商家库存按 ownerEntityId 隔离 |
| INV-G-002 | 所有权/位置分离 | 不由 warehouseId 推断所有权，不由 merchantId 推断仓库 |
| INV-G-003 | 防超卖 | 数据库条件更新 + affectedRows 检查 |
| INV-G-004 | 预占可靠 | 幂等、可释放、有有效期 |
| INV-G-005 | 支付与出库不双扣 | allocated 与 physical 出库分离 |
| INV-G-006 | 流水完整 | 每次变更有流水且只追加 |
| INV-G-007 | 多仓隔离 | 按仓库独立账本与分配策略 |
| INV-G-008 | 可核对 | 定期对账，异常可补偿修复 |

## 2. 库存所有权与仓库模型

### 2.1 两个正交维度

| 维度 | 字段 | 含义 |
|---|---|---|
| 库存所有权 | `owner_entity_id` + `business_entity_type` | 这批货是谁的：PLATFORM_SELF 或某个 MERCHANT |
| 物理存放 | `warehouse_id` | 这批货在哪里：自营仓、商家仓、平台仓、第三方仓 |

二者正交，禁止互相推断。商家自有库存可以放在平台仓；平台自营库存也可以放在第三方仓；寄售库存的所有权按合同约定。

库存账本唯一键：`(tenant_id, owner_entity_id, sku_id, warehouse_id, stock_status)`。首期 tenant 单值由服务端填充。

### 2.2 场景映射

| 场景 | ownerEntityId | warehouseId | 说明 |
|---|---|---|---|
| 平台自营库存 | 平台自营经营主体 | 自营仓 / 第三方仓 | 所有权与存放可不同 |
| 商家自有库存 | 对应商家 | 商家仓 / 平台仓 | 商家可借用平台仓 |
| 商家寄售库存 | 按合同约定 | 平台仓 / 合作仓 | 归属规则 OPEN |
| 第三方仓代管 | 按合同约定 | 第三方仓 | 归属规则 OPEN |

## 3. 库存账本与公式

### 3.1 字段定义

| 字段 | 含义 |
|---|---|
| `total_stock` | 当前仓内实物库存，含未支付预占与已支付待出库 |
| `available_stock` | 可被新预占的库存 |
| `reserved_stock` | 待支付订单预占 |
| `allocated_stock` | 已支付、尚未出库的履约占用 |
| `locked_stock` | 人工冻结、质检隔离、残次品等不可售库存 |
| `sold_stock` | 累计成功出库数量，历史统计，不参与物理公式 |
| `version` | 每次库存变更递增 |

### 3.2 不变量

```
total_stock = available_stock + reserved_stock + allocated_stock + locked_stock
available_stock = total_stock - reserved_stock - allocated_stock - locked_stock
所有字段 >= 0
```

所有变更必须在同一本地事务内完成：余额更新 + 预占数量变化 + 库存流水写入，并检查 `affectedRows = 1`。零行是业务冲突，不是成功。

## 4. 库存状态与转换

### 4.1 状态维度

库存账本状态由数量派生，不设单一 status 字段掩盖部分出库：

- 可售 AVAILABLE：available_stock > 0。
- 预占 RESERVED：存在未确认的 reserved 数量。
- 已分配 ALLOCATED：支付确认后的占用。
- 冻结 LOCKED：locked_stock > 0。
- 缺货 OUT_OF_STOCK：available_stock = 0。

预占记录自身维护数量守恒：`reserved + allocated + shipped + released = original_quantity`，状态由剩余数量派生。

### 4.2 原子转换表

| 操作 | 库存变化 | 前提 |
|---|---|---|
| 入库 | total +q，available +q | 唯一入库业务键 |
| 预占 | available -q，reserved +q | available ≥ q，SKU/仓库有效 |
| 未支付释放 | reserved -q，available +q | 对应 reservation 未释放且剩余 reserved ≥ q |
| 支付确认 | reserved -q，allocated +q | 支付成功唯一确认，对应 reserved ≥ q |
| 已支付未出库取消 | allocated -q，available +q | 履约冻结、取消许可、退款策略已确定 |
| 出库 | allocated -q，total -q，sold +q | 分配归属匹配，可出库数量 ≥ q |
| 冻结/解冻 | available ↔ locked | 不得冻结他人预占/分配 |
| 盘亏 | total -q，available -q | 超 available 需异常审批 |
| 退货入库 | total +q，available +q 或 locked +q | 已收货质检；退款成功本身不补库存 |

**红线**：支付确认不减 total，出库不再减 available，二者不可互换、不可重复。

## 5. 预占模型与幂等

### 5.1 预占记录

`stock_reservation` 关联：order_item_id、owner_entity_id、warehouse_id、allocation_id、original_quantity、reserved_quantity、allocated_quantity、shipped_quantity、released_quantity、expire_time。

- 唯一键 `(tenant_id, order_item_id, warehouse_id, allocation_revision)`。
- 每次动作以 `(operation_type, business_line_id)` 唯一流水去重。
- 重复操作返回原结果，不新增流水。
- 不能仅凭 Redis 锁或当前库存数量推断操作已执行。

### 5.2 幂等键

| 操作 | 幂等依据 |
|---|---|
| 预占 | `reservation_idempotency_key` |
| 支付确认 | 支付事实 ID + reservationNo |
| 释放 | `reservation_no + operation_type + business_line_id` |
| 出库 | `fulfillment_no + line_no + shipment_no` |
| 调整/盘点 | 调整单号 + 行号 |

## 6. 批量预占与防超卖

### 6.1 原子性

一笔交易的多个 SKU 预占必须在库存域的同一本地事务中完成：

1. 按固定顺序 `(owner_entity_id, warehouse_id, sku_id)` 排序，避免死锁。
2. 逐行执行 `UPDATE ... WHERE available_stock >= qty` 并检查 affectedRows。
3. 任一行失败则整批回滚，返回失败明细（缺货 SKU、仓库、数量）。
4. 全部成功后写同一 `reservation_group`，供订单创建与后续释放引用。

同库 MySQL 死锁可对完整幂等用例有限重试，不能重试部分行。

### 6.2 防超卖措施

1. **数据库条件更新是最终保障**，不使用“先查后改”。
2. Redis 仅用于限流、热点 SKU 保护与缓存展示，不参与提交判定。
3. 热点 SKU 可分段库存或排队，但每段仍以数据库原子扣减为准。
4. MQ 削峰只降低并发压力，不能替代原子扣减。
5. 预占有效期到期由持久任务处理，且处理前必须核实支付状态。

### 6.3 超时释放流程

超时任务只表示"需要检查"：

1. 领取持久任务租约。
2. 向支付中心核实支付结果；未知则继续查单，不释放。
3. 明确未支付后，在事务内 CAS 释放预占 + 锁券 + 关闭订单。
4. 写库存流水与释放结果；重复执行幂等拒绝。

## 7. 多仓库存与分配

### 7.1 分配策略

预留以下策略，按确定性优先级组合，最后以 `warehouse_id` 打破平局：

1. 配送范围与时效规则。
2. 库存充足优先。
3. 物流成本优先。
4. 仓库负载均衡。
5. 指定仓库（用户可选）。
6. 商家指定仓库。

分配时必须同时满足：库存所有权匹配、SKU 在该仓可售、仓库营业状态正常、配送范围可达、特殊存储要求满足。

### 7.2 分配时点

- **下单时定仓**：交易中心预占时固定 `owner_entity_id + warehouse_id + allocation_id`，支付后不再重新选仓。
- 支付成功只确认对应分配，生成履约任务引用同一 `allocation_id`。
- 改仓必须冻结旧任务，在同一事务释放旧 allocated 并占用新仓 allocated，生成新 `allocation_revision` 与审计；不得直接改历史流水或已出库行。
- 缺货换仓失败时保持旧分配或进入人工异常，不丢占用。

### 7.3 多仓与拆单

- 按经营主体拆子订单，按仓库/履约策略拆履约单，两者不是同一维度。
- 同一子订单可由多个仓库发货；库存中心返回每行的分配明细供订单与履约中心引用。
- 单行拆多仓是否首期开放为 OPEN（DEC-INV-003）。

## 8. 退货入库、残次与锁定库存

### 8.1 退货入库

- 退款成功本身**不增加库存**；只有退货商品被仓库实际收货并质检后才补库存。
- 质检合格：`total +q，available +q`（或按策略入 locked）。
- 质检不合格/残次：`total +q，locked +q`，进入异常或报废流程，不进入可售。
- `sold_stock` 不倒减，退货量单独统计。

### 8.2 冻结与解锁

- 冻结：available → locked，必须有原因、操作者、权限与前后值。
- 解冻：locked → available，校验数量与归属。
- 不得冻结他人已预占/已分配的库存。
- 人工调整必须有审批与流水，流水只追加不修改。

### 8.3 盘点

盘盈按入库处理；盘亏 `total -q，available -q`，超过 available 的部分需要异常审批，不得侵占交易库存。

## 9. 流水、对账与异常修复

### 9.1 库存流水

`inventory_transaction` 只追加，记录：流水号、业务类型、业务单号、ownerEntityId、warehouseId、skuId、变更前后各数量、数量、操作者、traceId、createdAt。唯一键 `(operation_type, business_line_id)` 防重复。

### 9.2 一致性核对

定时任务检查：

- `total = available + reserved + allocated + locked`。
- 预占记录 `reserved + allocated + shipped + released = original`。
- 所有字段非负。
- 订单/履约数量摘要与库存流水匹配。

发现不一致生成异常单，进入重试或人工处理，不直接改库修数（修复也必须以新流水形式记录）。

### 9.3 异常场景

| 场景 | 处理 |
|---|---|
| 预占成功、订单创建失败 | 按 reservationNo 幂等释放 |
| 支付成功、库存确认失败 | 重试 + 补偿，不重复确认 |
| 取消与支付成功并发 | 以支付权威事实裁决；已支付走售后，不释放 allocated |
| 重复释放/重复扣减 | 幂等拒绝，无新流水 |
| 仓库实物不足 | 进入异常、冻结分配、人工处理 |
| 消息重复/乱序 | eventId + aggregateVersion 去重与版本校验 |

## 10. 逻辑数据模型（非 DDL）

| 表 | 用途 | 关键约束 |
|---|---|---|
| `inventory_stock` | 库存账本 | `(owner_entity_id, warehouse_id, sku_id, stock_status)` 唯一；字段非负；version |
| `stock_reservation` | 预占记录 | `(order_item_id, warehouse_id, allocation_revision)` 唯一；数量守恒 |
| `stock_reservation_line` | 预占行明细 | `(reservation_no, sku_id)` 唯一 |
| `inventory_transaction` | 库存流水 | `(operation_type, business_line_id)` 唯一；只追加 |
| `inventory_adjustment` | 调整/盘点单 | 审批状态、原因、操作者 |
| `inventory_reconciliation_task` | 对账异常单 | 状态、重试次数、处理结果 |

## 11. 接口设计

### 11.1 内部接口

| 接口 | 用途 |
|---|---|
| `POST /internal/v1/inventory/reservations` | 批量预占（含 group、有效期、owner、warehouse） |
| `GET /internal/v1/inventory/reservations/{reservationNo}` | 查询预占结果（超时核对） |
| `POST /internal/v1/inventory/reservations/{reservationNo}/confirm` | 支付确认 reserved→allocated |
| `POST /internal/v1/inventory/reservations/{reservationNo}/release` | 幂等释放 |
| `POST /internal/v1/inventory/allocations/{allocationId}/dispatch` | 出库 allocated→shipped，total -q，sold +q |
| `POST /internal/v1/inventory/returns` | 退货质检入库 |
| `POST /internal/v1/inventory/adjustments` | 冻结/解冻/盘点调整 |
| `GET /internal/v1/inventory/query` | 按 owner+warehouse+sku 查询可售（缓存非权威） |

所有接口携带 `requestId / traceId`，返回受影响行数与幂等结果。

### 11.2 核心预占请求示意

```json
{
  "tradeNo": "T20261210000001",
  "reservationIdempotencyKey": "RES_T20261210000001",
  "expireTime": "2026-12-10T14:30:00+08:00",
  "lines": [
    {
      "orderItemId": 50001,
      "ownerEntityId": 1,
      "businessEntityType": "PLATFORM_SELF",
      "skuId": 10001,
      "warehouseId": 9001,
      "quantity": 2
    },
    {
      "orderItemId": 50002,
      "ownerEntityId": 20001,
      "businessEntityType": "MERCHANT",
      "skuId": 20001,
      "warehouseId": 9002,
      "quantity": 1
    }
  ]
}
```

响应需逐行返回成功/失败、reservationNo、分配数量与缺货明细；整批失败时不保留任何预占。

## 12. 事件设计

### 12.1 发布

| 事件 | 触发 | 消费者 |
|---|---|---|
| InventoryReserved | 预占成功 | 订单、交易 |
| InventoryReserveFailed | 预占失败 | 交易 |
| StockConfirmed | 支付确认 reserved→allocated | 订单、履约 |
| StockReleased | 释放成功 | 订单、交易、营销 |
| StockDispatched | 出库成功 | 履约、订单、财务 |
| StockReturned | 退货质检入库 | 售后、结算 |
| InventoryInconsistent | 对账异常 | 运维、人工队列 |

事件通过 Outbox 与业务事务同事务提交，eventId 唯一，消费方幂等并按 aggregateVersion 拒绝旧版本。

### 12.2 消费

`PaymentSucceeded`（触发确认）、`OrderCancelled` / `TradeClosed`（触发释放）、`ShipmentDispatched`（触发出库）、`AfterSaleReceived`（触发退货入库）。

## 13. 验收用例

| 编号 | 场景 | 预期 |
|---|---|---|
| INV-AT-001 | 并发购买最后一件商品 | 仅一笔预占成功，其余缺货 |
| INV-AT-002 | 相同 reservationKey 重复预占 | 返回原结果，不重复扣减 |
| INV-AT-003 | 多 SKU 批量预占部分失败 | 整批回滚，无残留预占 |
| INV-AT-004 | 支付确认后查询可售 | 可售不回补，allocated 增加 |
| INV-AT-005 | 出库后库存 | allocated 减少，total 减 q，sold 加 q |
| INV-AT-006 | 支付与取消并发 | 以支付权威裁决，不双释放 |
| INV-AT-007 | 重复释放 | 幂等拒绝，无新流水 |
| INV-AT-008 | 重复出库事件 | 无重复扣减与流水 |
| INV-AT-009 | 自营与商家库存隔离 | 查询/预占按 ownerEntityId 过滤 |
| INV-AT-010 | 商家仓存平台货 | 所有权与仓库位置可不同 |
| INV-AT-011 | 冻结他人预占 | 拒绝 |
| INV-AT-012 | 退货质检合格/残次 | 分别入 available / locked，sold 不回退 |
| INV-AT-013 | 库存不变量检查 | total = available+reserved+allocated+locked |
| INV-AT-014 | 预占记录守恒 | reserved+allocated+shipped+released = original |
| INV-AT-015 | 对账异常修复 | 以新流水修正，历史流水不变 |
| INV-AT-016 | 事件乱序 | aggregateVersion 拒绝旧状态 |

## 14. 待确认决策与下一步

| 编号 | 事项 | 状态 |
|---|---|---|
| DEC-INV-001 | 库存公式纳入 allocated（P0） | **待确认，DDL 前必须关闭** |
| DEC-INV-002 | Saga 编排 vs 同库事务边界 | 待确认 |
| DEC-INV-003 | 单行拆多仓/多履约单 | `CONFIRMED`（非 CLOSED，2026-12-10）：首期开放受控一明细多仓；见 INVENTORY-DECISION-CLOSURE-002，阶段 E 已关闭 |
| DEC-INV-004 | 预占有效期配置 | 待确认（数值已由 DEC-BIZ-006 确认，配置归属待验收） |
| DEC-INV-005 | 寄售/第三方仓所有权 | 待确认 |
| DEC-INV-006 | 库存流水保留周期与归档 | `CONFIRMED`（非 CLOSED，2026-12-10）：首期不归档、周期待定；见 INVENTORY-DECISION-CLOSURE-002，阶段 E 已关闭 |

> **状态同步记录（阶段 E 预核查）**：DEC-INV-003／006 原为“待确认”，已按 INVENTORY-DECISION-CLOSURE-002 同步为 `CONFIRMED`（非 CLOSED）；DEC-INV-001／002／004／005 仍为待确认。状态同步不等于阻塞关闭。

> **编号与口径提示**：用户另行提交的 V1.0 草案第 14 章也使用 DEC-INV-101～116 编号，但与本表 001～006 含义不同；其 16 项已逐项裁决，见 [DEC-INV-101～116 正式决策记录](../02-业务总体设计/DEC-INV-DECISIONS.md)。草案的 `on_hand_qty` 数量模型与“支付确认即减实物账本”口径**未获批准**，本 PRD 第 3、4 章为库存公式与扣减动作的唯一权威口径。两套编号的重编须评审会决定，重编前不得混用或生成 DDL。

**当前状态**：设计草案完成，等待与交易、订单、履约、售后中心交叉评审；未进入 DDL 与代码实现。

**下一步**：`PAYMENT-001-支付中心PRD.md`，重点确定支付单粒度（统一支付/分单支付）、资金分摊、退款上限与支付回调幂等，并在其中一并关闭 DEC-BIZ-003 与 DEC-INV-002。

