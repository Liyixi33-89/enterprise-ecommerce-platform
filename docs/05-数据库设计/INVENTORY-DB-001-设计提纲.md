# INVENTORY-DB-001 库存中心数据库设计提纲（非 DDL）

状态：早期设计提纲，**其设计结论已被 [INVENTORY-DB-001-库存中心数据库设计.md](INVENTORY-DB-001-库存中心数据库设计.md) 取代**；本文件仅保留阶段规划与交付检查项供追溯，不作为实施依据。

依赖：[DEC-INV-DECISIONS.md](../02-业务总体设计/DEC-INV-DECISIONS.md) 第 0.4／0.5 节；[INVENTORY-001 库内版本](../03-核心业务中心PRD/INVENTORY-001-库存中心PRD.md) 第 3／4／9／10 章。

> 本文件只定义表的用途、字段组、键与索引策略、约束、事务边界、并发更新要点、归档策略与验收映射。**不含 CREATE TABLE / ALTER TABLE / Flyway 脚本；不生成任何 DDL。** 七项前置阻塞未全部关闭前，不得据此建表。

## 0. 生效口径与边界

| 项目 | 冻结口径 |
|---|---|
| 权威账本 | `total / available / reserved / allocated / locked / sold`，库存中心唯一权威销售账本 |
| 不变量 | `total = available + reserved + allocated + locked`；所有字段 ≥ 0；`sold` 为累计统计，不参与公式 |
| 可售公式 | `available = total - reserved - allocated - locked`，计算字段，禁止独立写入 |
| 支付确认 | `reserved -q，allocated +q`，**`total` 不变** |
| 仓库出库 | `allocated -q，total -q，sold +q`，`total` 全程只减一次 |
| 物理库存 | 只读投影／对账凭证；**不建立第二套可写库存权威账本**（PREM-001） |
| 唯一键 | `(tenant_id, owner_entity_id, warehouse_id, sku_id, stock_status)` |
| 防超卖 | MySQL 条件更新 + 事务 + `affectedRows = 1`；Redis 不参与提交判定 |

**已吸收的声明输入**：预占有效期 30 分钟为冻结初始基线（统一配置，变更走正式决策）；同一订单明细允许多个仓库预占明细，子订单不按仓库拆分。两项的正式关闭记录仍待形成，见第 6 章。

## 1. 表清单总览（DB-01～DB-10）

| 阶段 | 表（逻辑名） | 用途 | 权威归属 |
|---|---|---|---|
| DB-01 | `inv_warehouse` | 仓库基础信息 | 仓储主数据 |
| DB-02 | `inventory_stock` | 库存账户／销售库存账本 | 库存中心 |
| DB-03 | `stock_reservation` | 库存预占单 | 库存中心 |
| DB-04 | `stock_reservation_line` | 预占明细（多 SKU／多仓拆分） | 库存中心 |
| DB-05 | `inventory_transaction` | 销售库存流水（只追加） | 库存中心 |
| DB-06 | `physical_stock_projection` | 物理在库投影／对账凭证（只读） | WMS 或仓储模块维护 |
| DB-07 | `inventory_operation` | 幂等记录与请求摘要 | 库存中心 |
| DB-08 | `inventory_adjustment` / `inventory_stock_count` | 调整单、盘点单与审批 | 库存中心 |
| DB-09 | `inventory_outbox_event` | 事件持久化与投递状态 | 库存中心 |
| DB-10 | `inventory_reconciliation_task` / `inventory_reconciliation_diff` | 对账任务与差异修复追踪 | 库存中心 |

## 2. 逐表设计提纲

### DB-01 `inv_warehouse`

- **字段组**：`warehouse_code`（唯一）、`warehouse_name`、`warehouse_type`（自营仓／商家仓／公共仓）、`warehouse_status`、`region_code`、`address`、`created_at`、`updated_at`。
- **键与索引**：主键 `id`；唯一键 `uk_warehouse_code`；普通索引 `idx_region_status (region_code, warehouse_status)`。
- **约束**：仓库信息**不含库存归属关系**；一个公共仓可存放多个经营主体库存。
- **事务边界**：主数据维护独立事务，不参与库存预占事务。
- **归档**：无（主数据）。

### DB-02 `inventory_stock`（核心账本）

- **字段组**：`tenant_id`、`owner_entity_id`、`business_entity_type`（`PLATFORM_SELF` / `MERCHANT`）、`merchant_id`（可空）、`warehouse_id`、`sku_id`、`stock_status`、`total_stock`、`reserved_stock`、`allocated_stock`、`locked_stock`、`sold_stock`、`version`、`account_status`（`ACTIVE`/`FROZEN`/`DISABLED`）、`created_at`、`updated_at`。
- **可售字段**：`available_stock` 为计算字段，**不落可独立写入的权威列**；如需冗余，必须同事务维护并以不变量校验。
- **键与索引**：主键 `id`；唯一键 `uk_entity_warehouse_sku_status (tenant_id, owner_entity_id, warehouse_id, sku_id, stock_status)`；普通索引 `idx_owner_sku (owner_entity_id, sku_id)`、`idx_warehouse (warehouse_id)`。
- **约束**：`total/reserved/allocated/locked/sold >= 0`；`reserved + allocated + locked <= total`；版本递增；账户冻结不自动释放存量占用。
- **事务边界**：所有数量变更必须与流水、预占数量变化、Outbox 同事务提交；`affectedRows` 必须为 1。
- **归档**：账户本身不归档；历史变化由 DB-05 流水承载。

### DB-03 `stock_reservation`

- **字段组**：`reservation_no`、`trade_no`、`parent_order_no`、`user_id`、`business_request_no`、`idempotency_key`（含调用方标识）、`expire_time`、`confirmed_at`、`released_at`、`created_at`、`updated_at`。
- **状态表达**：`reservation_status` 仅作控制状态（如 `RESERVED` / `EXPIRED` / `EXCEPTION`）；业务进度由 DB-04 的 `reserved/allocated/shipped/released` 数量派生，**禁止用一列 status 表达全部进度**。
- **键与索引**：唯一键 `uk_reservation_no`、`uk_caller_idempotency (caller_id, idempotency_key)`；普通索引 `idx_trade_no`、`idx_expire_status (expire_time, reservation_status)`。
- **事务边界**：预占创建、支付确认、释放均在同一本地事务内写本表 + DB-04 + DB-05 + DB-09。
- **归档**：有效期与关闭后保留策略依赖库内 DEC-INV(库内)-006，未关闭前不设计归档删除。

### DB-04 `stock_reservation_line`

- **字段组**：`reservation_no`、`reservation_item_no`、`order_item_no`、`owner_entity_id`、`warehouse_id`、`sku_id`、`allocation_id`、`allocation_revision`、`original_quantity`、`reserved_quantity`、`allocated_quantity`、`shipped_quantity`、`released_quantity`、`created_at`、`updated_at`。
- **守恒约束**：`reserved + allocated + shipped + released = original_quantity`；一订单明细可对应多行（多仓拆分）。
- **键与索引**：唯一键 `(tenant_id, reservation_no, order_item_no, warehouse_id, allocation_revision)`；普通索引 `idx_order_item (order_item_no)`、`idx_allocation (allocation_id)`。
- **事务边界**：与 DB-02／DB-03／DB-05／DB-09 同事务；死锁按 `(owner_entity_id, warehouse_id, sku_id, stock_status)` 固定顺序更新。
- **归档**：随预占单，依赖同一未关闭决策。

### DB-05 `inventory_transaction`

- **字段组**：`ledger_no`、`operation_type`、`business_line_id`、`owner_entity_id`、`warehouse_id`、`sku_id`、`total/reserved/allocated/locked/sold` 各组 `before/change/after`、`source_type`、`source_no`、`operator_id`、`trace_id`、`created_at`。
- **写入模型**：**只追加**；禁止 UPDATE／DELETE；纠错以反向流水、冲销单或调整单实现。
- **键与索引**：唯一键 `uk_operation_line (operation_type, business_line_id)`；普通索引 `idx_owner_sku_time (owner_entity_id, sku_id, created_at)`、`idx_source (source_type, source_no)`。
- **事务边界**：与对应账本变更同事务写入。
- **归档**：保留周期与归档策略 OPEN（BLOCK-INV-005），未关闭前不设计归档任务。

### DB-06 `physical_stock_projection`（PREM-001 校正后的物理库存位置）

- **定位**：物理在库的**只读投影／对账凭证**。若建设独立 WMS，物理库存权威归 WMS；若首期不建 WMS，由仓储模块维护独立物理台账，**库存中心不持有第二套可写权威账本**。
- **字段组**：`warehouse_id`、`sku_id`、`owner_entity_id`（适用时）、`physical_on_hand`、`last_synced_at`、`source_system`、`sync_status`。
- **键与索引**：唯一键 `(warehouse_id, sku_id, owner_entity_id, source_system)`。
- **同步规则**：支付确认时物理投影**不变**；仓库出库时投影 `-q`，与 DB-02 的 `total -q` 对账；差异进入 DB-10。
- **注意**：不使用 `on_hand_qty` 作为物理字段命名，避免与销售账本语义混淆。

### DB-07 `inventory_operation`

- **字段组**：`idempotency_key`、`caller_id`、`operation_type`、`request_digest`、`status`（处理中／成功／失败）、`result_summary`、`retry_count`、`created_at`、`updated_at`。
- **规则**：同键摘要相同返回原结果；摘要不同返回幂等冲突；处理中返回可查操作号。
- **键与索引**：唯一键 `(caller_id, idempotency_key)`；普通索引 `idx_status_retry (status, retry_count)`。

### DB-08 `inventory_adjustment` / `inventory_stock_count`

- **字段组**：调整单／盘点单主表：`adjustment_no` / `count_no`、`owner_entity_id`、`warehouse_id`、`reason`、`approval_status`、`operator_id`、`approved_by`；明细表：`sku_id`、`quantity`、`before/after`。
- **约束**：人工调整与盘点差异必须有审批、原因与流水；盘亏超可售部分需异常审批，不得侵占交易库存；盘盈按入库处理。
- **事务边界**：审批通过后在与 DB-02／DB-05／DB-09 同一事务记账，不直接改数字。

### DB-09 `inventory_outbox_event`

- **字段组**：`event_id`（唯一）、`event_type`、`event_version`、`aggregate_type`、`aggregate_id`、`aggregate_version`、`payload`、`trace_id`、`delivery_status`、`retry_count`、`created_at`。
- **规则**：与业务事务同事务提交；消费方按 `eventId` 幂等、按 `aggregateVersion` 拒绝旧版本；失败重试与死信管理。
- **键与索引**：唯一键 `uk_event_id`；普通索引 `idx_status_retry (delivery_status, retry_count)`。

### DB-10 `inventory_reconciliation_task` / `inventory_reconciliation_diff`

- **字段组**：任务：`task_no`、`check_type`、`scope`、`status`、`retry_count`；差异：`diff_no`、`source_type`、`source_no`、`expected_qty`、`actual_qty`、`repair_ticket_no`、`approval_status`、`before/after`、`resolved_at`。
- **对账项**：`total = available + reserved + allocated + locked`；预占记录守恒；DB-02 与 DB-06 投影差异；订单／履约数量摘要与流水匹配。
- **约束**：发现差异禁止直接改库修数；必须生成异常单、关联单据、审批后以补偿流水修复。

## 3. 并发更新 SQL 基线（设计示意，非 DDL 实施）

预占（按固定顺序逐行执行，检查 `affectedRows = 1`）：

```sql
UPDATE inventory_stock
   SET reserved_stock = reserved_stock + #{qty},
       version = version + 1,
       updated_at = NOW()
 WHERE tenant_id = #{tenantId}
   AND owner_entity_id = #{ownerEntityId}
   AND warehouse_id = #{warehouseId}
   AND sku_id = #{skuId}
   AND stock_status = 'GOOD'
   AND account_status = 'ACTIVE'
   AND total_stock - reserved_stock - allocated_stock - locked_stock >= #{qty};
```

支付确认：`SET reserved_stock = reserved_stock - #{qty}, allocated_stock = allocated_stock + #{qty}`，条件 `reserved_stock >= #{qty}`。

释放：`SET reserved_stock = reserved_stock - #{qty}`，条件 `reserved_stock >= #{qty}`；可售由公式派生，不写独立列。

出库：`SET allocated_stock = allocated_stock - #{qty}, total_stock = total_stock - #{qty}, sold_stock = sold_stock + #{qty}`，条件 `allocated_stock >= #{qty}`。

> 影响 0 行须区分库存不足／账户不存在／账户不可用；影响多于 1 行属数据异常，告警并阻断。死锁有限次数重试，重试保持原幂等键。

## 4. 事务边界

| 操作 | 同事务写入 | 前置校验 |
|---|---|---|
| 批量预占 | DB-02 + DB-03 + DB-04 + DB-05 + DB-07 + DB-09 | 所有 SKU 可售充足，否则整批回滚 |
| 支付确认 | DB-02 + DB-03 + DB-04 + DB-05 + DB-09 | 支付权威事实；预占未释放；幂等 |
| 释放（超时） | DB-03 + DB-04 + DB-02 + DB-05 + DB-09 | 先向支付中心核实，未知则查单不释放 |
| 仓库出库 | DB-02 + DB-04 + DB-05 + DB-09，投影同步标记 | 履约出库凭证、分配归属、防重复 |
| 退货入库 | DB-02 + DB-05 + DB-09 | 仓库验收凭证；良品入可售、残次入 locked |

跨交易／订单／券仍按 TRADE-001 Saga 编排；库存域内部为本地事务，不混用两者边界。

## 5. 每张表的交付检查项（进入正式 DDL 前逐项补齐）

- 字段定义与数据类型（数量用整数，金额用 DECIMAL(18,2)，禁止浮点）。
- 主键、唯一索引与普通索引的完整 DDL 语法。
- 外键策略及跨模块关联规则（模块化单体不跨模块写表）。
- 数量约束与状态约束（含 CHECK 策略与数据库版本兼容）。
- 逻辑删除策略。
- 并发更新 SQL 与 `affectedRows` 检查。
- 事务边界与回滚条件。
- 数据保留及归档策略（依赖库内 DEC-INV-006）。
- 对应验收用例。

## 6. 阻塞状态与验收映射

| 阻塞 | 状态 | 对 DB-001 的限制 |
|---|---|---|
| BLOCK-INV-001 编号冲突 | 未关闭 | 表／字段注释中引用决策前须先建立编号映射表 |
| BLOCK-INV-002 DEC-BIZ-005 | 未关闭 | 扣减口径已按 0.4 冻结，但正式关闭记录待形成 |
| BLOCK-INV-003 DEC-BIZ-006 | 数值已吸收，正式关闭待记录 | 30 分钟进配置，不硬编码 |
| BLOCK-INV-004 库内 DEC-INV-003 | 粒度已吸收，正式关闭待记录 | 明细表按“一明细多仓”预留，首期开放范围待关闭确认 |
| BLOCK-INV-005 库内 DEC-INV-006 | 未关闭 | 流水与预占表不设计归档删除 |
| BLOCK-INV-006／007 旧公式同步 | 未关闭 | 字段命名以本文口径为准，不以旧文档为准 |

验收用例映射沿用 INVENTORY-001 第 13 章 `INV-AT-001～016`；其中支付确认后可售不回补（`INV-AT-004`）、出库 `total -q`（`INV-AT-005`）、不变量（`INV-AT-013`）与预占守恒（`INV-AT-014`）为 P0 必测项。
