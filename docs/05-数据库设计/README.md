# 03-数据库设计

版本：V1.1（基线重建稿）
日期：2026-12-10

## 文件清单
- DB-01《仓库表设计》
- DB-02《库存账户表设计》
- DB-03《库存预占主表设计》
- DB-04《库存预占明细表设计》
- DB-05《库存流水表设计》
- DB-06《库存调整单表设计》
- DB-06《第二轮专项审查记录》
- DB-07《重试、死信与补偿表设计》（恢复稿 `SUPERSEDED`，原始文件已找到）
- DB-07《第一轮专项审查记录》（`SUPERSEDED`：前提作废、结论保留，已被 DJMP `REVIEW-002` 取代）
- DB-07《设计记录待恢复》（已被取代，仅追溯）
- DB-08《幂等设计记录》
- DB-09《设计记录待恢复》
- DB-10《对账设计记录》
- 数据库设计进度与门禁状态

## 重要说明
本次文件包在新版文件命名下回填原项目详细设计：DB-01～DB-06 正文为对应旧版文档全文，下方附旧版总览类文档归档。DB-07 已按需求方提供的历史信息落为恢复稿，**但该恢复稿已被 DJMP 原始文件取代**（原文 1481 行、九张表、178 字段，DDL 亦已生成于 `distributed-job-platform/database/ddl/V006__retry_dlq_cmp.sql`）；本目录的 DB-07 两份文档仅作过程留痕，后续以 DJMP 仓库 `03-数据库设计/11-DB07版本与完整性审查.md`（`DB07-REVIEW-002`）为准。DB-09 原始内容不可可靠恢复；DB-08/DB-10 仅保留当前可确认的依赖和设计要求，不能替代原始完整文档。

> **编号归属提示**：本文档包中 `DB-07` 同时出现在两处——库存中心旧版归档把物理库存表记为 DB-07，而现行恢复稿 `DB-07-重试、死信与补偿表设计` 属 DJMP（任务调度与消息处理平台）。已在恢复稿 §2.4 登记 CONF-DB-007，编号治理前不得互相引用。

本包不声明任何 DDL 已在目标 MySQL 8 环境执行验证。所有待评审、待确认事项均保留。


---

# 旧版归档：DATABASE-OVERVIEW.md

# 数据库设计总览（DATABASE-OVERVIEW）

状态：规划中（尚未编写）。依赖：TRADE / ORDER / INVENTORY / PAYMENT 四份 PRD 与核心实体关系、状态机冻结，且 DEC-BIZ-002 / 003 / 005 关闭、混合经营 ADR 同步完成。

计划内容：
- 分域表清单与数据归属（哪个中心拥有哪张表）。
- 统一规范：BIGINT 主键、DECIMAL(18,2) 金额、DATETIME(3)、逻辑删除与唯一索引、version 乐观锁、审计字段。
- 唯一约束与幂等键映射、索引按查询路径设计、外键策略、数据保留周期。
- Flyway 迁移与不可变版本策略、分库分表触发条件。

红线：核心域 PRD 与 OPEN 决策未冻结前不生成 DDL；字段归属不得由前端或推测决定。


---

# 旧版归档：INVENTORY-DB-001-库存中心数据库设计.md

# INVENTORY-DB-001 库存中心数据库设计

V1.0 设计草案 · 待评审 · 2026-12-10

| 属性 | 内容 |
|---|---|
| 文档编号 | INVENTORY-DB-001 |
| 状态 | 设计草案；**非可执行 Flyway 脚本** |
| 工程边界 | 八项前置阻塞已由阶段 E 验收关闭（8/8 `CLOSED`）；各分册仍为设计草案，采用临时编号映射、显式决策引用、待确认项隔离 |
| 禁止事项 | 不得把未关闭事项伪装为正式冻结决策；不得据此直接建表或发布脚本 |
| 前序文档 | [INVENTORY-DB-001 设计提纲](README.md)（早期提纲，本文取代其设计结论） |
| 决策依据 | [DEC-INV-DECISIONS.md](../02-业务总体设计/DEC-INV-DECISIONS.md) 第 0.4／0.5／1.2 节 |

## 1. 设计目标

支持平台自营与第三方商家库存隔离、多仓库存、SKU 级账户、多 SKU 全量预占、单明细多仓拆分、支付确认、双账本、调整盘点、只追加流水、Outbox 事件与对账修复。

## 2. 临时编号映射与显式决策引用

**编号治理原则**：本总览使用 `DB-01`～`DB-10` 作为表设计编号，**不新增、不覆盖任何 DEC-INV 编号**。引用决策时一律写明“草案编号／库内编号”与状态。

| 临时编号 | 表 | 显式决策引用（含状态） |
|---|---|---|
| DB-01 | `inv_warehouse` | DEC-INV-101 修正后冻结；AGENTS.md 基线“库存所有权 ≠ 仓库物理位置”；**仓库跨主体共享待确认** |
| DB-02 | `inv_stock_account` | DEC-INV-102 修正后冻结（唯一键含 tenant/status）；103／104 修正后冻结（total 模型与公式）；107 修正后冻结（reserved→allocated）；DEC-BIZ-005 已 `CONFIRMED`（非 CLOSED） |
| DB-03 | `inv_reservation` | DEC-INV-105／106／107／111 机制冻结；DEC-BIZ-006 数值已 `CONFIRMED`（非 CLOSED），阶段 E 已关闭；详见 DB-03 分册与 CONF-DB-002 |
| DB-04 | `inv_reservation_item` | 库内 DEC-INV-003 首期受控多仓已 `CONFIRMED`（非 CLOSED），阶段 E 已关闭；详见 DB-04 分册与 CONF-DB-003 |
| DB-05 | `inv_stock_ledger` | DEC-INV-113 只追加冻结；库内 DEC-INV-006 首期不归档已 `CONFIRMED`，周期仍 `PROPOSED`；详见 DB-05 分册与 CONF-DB-004 |
| DB-06 | `inv_stock_adjustment` | 用户已确定设计对象（2026-12-10）；V1.1 已含主表／明细表／执行记录表三表，待评审与实测；详见 DB-06 分册与 CONF-DB-005 第 12 项 |
| DB-07（原 DB-06／07） | `inv_physical_*` | PREM-001：物理投影只读，不建第二套可写权威账本；WMS 权威归属**待确认**；编号变更待治理 |
| DB-08 | `inv_stock_operation` | DEC-INV-111 幂等冻结 |
| DB-09 | `inv_stock_count` | DEC-INV-114 冻结；调整单已按用户定义改挂 DB-06，编号变更待治理 |
| DB-10 | `inv_outbox_event`／`inv_stock_reconciliation` | DEC-INV-113／114 冻结 |

## 3. 待确认项隔离清单（不进入本轮 DDL）

以下事项**仅登记，不固化为字段、索引、约束或脚本**；其来源状态在上表显式标注。

| 隔离项 | 状态 | 本轮处理 |
|---|---|---|
| DEC-BIZ-005 正式关闭 | 阶段 B 已 `CONFIRMED`（非 CLOSED），阶段 E 已关闭 | 支付确认规则按 0.4 口径设计；仍标注“引用待关闭决策”，实施前须补 `CLOSED` 记录 |
| DEC-BIZ-006 30 分钟配置归属 | 阶段 B 已 `CONFIRMED`（非 CLOSED），阶段 E 已关闭 | 仅设计 `expire_time` 字段；**不写死 30 分钟**，配置归属不在 DDL 表达 |
| 库内 DEC-INV-003 单明细多仓 | 阶段 C 已 `CONFIRMED`（非 CLOSED），阶段 E 已关闭 | DB-04 预留多行能力；首期受控开放范围不在本轮 DDL 固化 |
| 库内 DEC-INV-006 流水归档 | 首期不归档已 `CONFIRMED`，周期仍 `PROPOSED` | **不设计归档字段、归档表或归档任务** |
| 编号映射表正式化 | 阶段 D 已完成引用切换，阶段 E 已关闭 | 本总览用 DB-01～DB-10 临时编号；DEC-INV 引用已按治理表统一 |
| BUSINESS-ARCHITECTURE／ORDER-001／PROJECT-OVERVIEW 旧公式同步 | 阶段 D 已修订，阶段 E 已核对关闭 | DDL 以总览 §4 的 0.4 口径为准，不以旧文档为准；修订记录见 `INVENTORY-DOC-SYNC-001` |
| 物理库存权威归属（WMS vs 仓储模块） | 待确认 | DB-07 本轮不产出 DDL |
| 仓库是否跨经营主体共享 | 待确认 | DB-01 已含 `business_entity_id`，该字段语义在评审确认前不得解释为“物理仓归属” |

## 4. 设计输入冲突登记 CONF-DB-001

用户提供的设计草案第 4.1／4.2 节采用 `on_hand_qty / reserved_qty / unavailable_qty` 与 `available = on_hand - reserved - unavailable`，并规定“支付确认时 `on_hand_qty` 与 `reserved_qty` 同时减少”。

该口径与 [AGENTS.md](../../AGENTS.md) 第 35 行“支付确认 `reserved→allocated`、出库 `total-q`、禁止双扣”及已确认的第 0.4／0.5 节冲突，**不采纳为本设计依据**。DB-02 按以下映射实现：

| 草案字段 | 本设计字段（冻结口径） |
|---|---|
| `on_hand_qty` | `total_stock`（仓内实物在库，支付确认不减） |
| `reserved_qty` | `reserved_stock` |
| 草案无 | `allocated_stock`（已支付待出库） |
| `unavailable_qty` | `locked_stock` |
| `available_qty` | 计算字段 `available = total - reserved - allocated - locked`，**不落可写权威列** |
| 草案无 | `sold_stock`（累计出库统计） |

> 此项不是“重新讨论已冻结决策”：草案口径本身未获批准，本总览仅执行已确认的 0.4 口径。

## 5. 分册索引（按表拆分）

本文已按表拆分为六份独立设计文档；各分册保留原章节编号以便交叉引用，DDL 均为设计草案、**非可执行 Flyway 脚本**。

| 分册 | 表 | 文档 | 状态 |
|---|---|---|---|
| DB-01 | `inv_warehouse` | [DB-01 仓库基础表](DB-01-仓库表设计.md) | 设计草案 |
| DB-02 | `inv_stock_account` | [DB-02 库存账户表](DB-02-库存账户表设计.md) | 设计草案，含 CONF-DB-001 |
| DB-03 | `inv_reservation` | [DB-03 库存预占单](DB-03-预占主表设计.md) | 设计草案，含 CONF-DB-002 |
| DB-04 | `inv_reservation_item` | [DB-04 库存预占明细表](DB-04-预占明细表设计.md) | 初稿，含 CONF-DB-003 |
| DB-05 | `inv_stock_ledger` | [DB-05 库存流水表](DB-05-库存流水表设计.md) | V1.1 第一轮审查待修正/实测，含 CONF-DB-004 |
| DB-06 | `inv_stock_adjustment` | [DB-06 库存调整单](DB-06-库存调整单表设计.md)；[第二轮专项审查记录](DB-06-第二轮专项审查记录.md) | V1.1 基线 + §12 V1.2 设计响应草案；3 项 R2 决策已确认（整单原子／业务动作码／审批例外授权），审查仍未通过门禁，含 CONF-DB-005／006 |

共享的总则（编号映射、待确认项隔离、CONF-DB-001 口径冲突与评审结论）仍保留在本文；表级字段、DDL、索引、事务、验收与待评审事项以各分册为准。

## 6. 评审结论与下一步

DB-01～DB-06 已形成设计草案：DB-02 按 CONF-DB-001 采用冻结数量口径；DB-03 按 CONF-DB-002 修正术语／公式／状态并保留并发仲裁；DB-04 按 CONF-DB-003 修正支付确认 SQL、术语、CHECK 矛盾与门禁顺序；DB-05 按 CONF-DB-004 修正门禁表述、`locked_stock` 公式、遗漏的出库／冻结类型与归档状态，并完成 V1.1 第一轮专项审查（P0 3 项／P1 4 项，实测与评审未完成）；DB-06 已完成 V1.0 专项审查（P0 4 项／P1 6 项）并输出 DB-06 分册 §11 V1.1 完整修订版（主表＋明细表＋执行记录表、双维状态、30 项验收用例）；第二轮专项审查另形成 7 项问题（P0 4／P1 3，见 [审查记录](DB-06-第二轮专项审查记录.md)），分册 §12 给出 V1.2 设计响应草案，但实测、正式评审与依赖闭合均未完成，专项审查未通过。

**注意**：各分册所有 DDL 均为设计草案，**未关闭事项已隔离，不得视为正式冻结结论，也不得直接执行**；BLOCK-INV-001～008 已全部 `CLOSED`（见 [STAGE-E-ACCEPTANCE-001](../02-业务总体设计/STAGE-E-ACCEPTANCE-001.md)），阶段 E 门禁已通过。DB-05 专项审查仍为「待修正项」，DB-06 依赖其闭合；DB-03 三项评审与 DB-04 专项复核结果仍是定稿输入。**库存中心 DB-07（物理投影）不进本轮 DDL；DB-07 恢复稿属 DJMP 另一文档体系，见 [DB-07-重试、死信与补偿表设计](DB-07-重试、死信与补偿表设计.md) 与 CONF-DB-007。**


---

# 旧版归档：INVENTORY-DB-001-设计提纲.md

# INVENTORY-DB-001 库存中心数据库设计提纲（非 DDL）

状态：早期设计提纲，**其设计结论已被 [README.md](README.md) 取代**；本文件仅保留阶段规划与交付检查项供追溯，不作为实施依据。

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


---

# 旧版归档：TABLE-DESIGN.md

# 表设计（TABLE-DESIGN）

状态：规划中（尚未编写）。依赖：README.md 与四份核心域 PRD。

计划内容（逐表输出，不含未冻结内容）：
- 用户/商家域、商品域、购物车与营销域。
- 交易订单域、库存域、支付域。
- 履约物流域、售后域、结算财务域、平台权限域。
- 每表字段、类型、默认值、唯一约束、索引、注释、归属中心与生命周期。

红线：已确认的经营主体模型必须落为字段与约束；`ownerEntityId` 与 `warehouseId` 不得互相推断。
