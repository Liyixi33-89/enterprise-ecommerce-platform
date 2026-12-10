# INVENTORY-DB-001 库存中心数据库设计

V1.0 设计草案 · 待评审 · 2026-12-10

| 属性 | 内容 |
|---|---|
| 文档编号 | INVENTORY-DB-001 |
| 状态 | 设计草案；**非可执行 Flyway 脚本** |
| 工程边界 | 八项前置阻塞已由阶段 E 验收关闭（8/8 `CLOSED`）；各分册仍为设计草案，采用临时编号映射、显式决策引用、待确认项隔离 |
| 禁止事项 | 不得把未关闭事项伪装为正式冻结决策；不得据此直接建表或发布脚本 |
| 前序文档 | [INVENTORY-DB-001 设计提纲](INVENTORY-DB-001-设计提纲.md)（早期提纲，本文取代其设计结论） |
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
| DB-01 | `inv_warehouse` | [DB-01 仓库基础表](INVENTORY-DB-01-仓库基础表.md) | 设计草案 |
| DB-02 | `inv_stock_account` | [DB-02 库存账户表](INVENTORY-DB-02-库存账户表.md) | 设计草案，含 CONF-DB-001 |
| DB-03 | `inv_reservation` | [DB-03 库存预占单](INVENTORY-DB-03-库存预占单.md) | 设计草案，含 CONF-DB-002 |
| DB-04 | `inv_reservation_item` | [DB-04 库存预占明细表](INVENTORY-DB-04-库存预占明细表.md) | 初稿，含 CONF-DB-003 |
| DB-05 | `inv_stock_ledger` | [DB-05 库存流水表](INVENTORY-DB-05-库存流水表.md) | V1.1 第一轮审查待修正/实测，含 CONF-DB-004 |
| DB-06 | `inv_stock_adjustment` | [DB-06 库存调整单](INVENTORY-DB-06-库存调整单.md) | V1.1 完整修订版待评审/实测，含 CONF-DB-005 |

共享的总则（编号映射、待确认项隔离、CONF-DB-001 口径冲突与评审结论）仍保留在本文；表级字段、DDL、索引、事务、验收与待评审事项以各分册为准。

## 6. 评审结论与下一步

DB-01～DB-06 已形成设计草案：DB-02 按 CONF-DB-001 采用冻结数量口径；DB-03 按 CONF-DB-002 修正术语／公式／状态并保留并发仲裁；DB-04 按 CONF-DB-003 修正支付确认 SQL、术语、CHECK 矛盾与门禁顺序；DB-05 按 CONF-DB-004 修正门禁表述、`locked_stock` 公式、遗漏的出库／冻结类型与归档状态，并完成 V1.1 第一轮专项审查（P0 3 项／P1 4 项，实测与评审未完成）；DB-06 已完成 V1.0 专项审查（P0 4 项／P1 6 项）并输出 DB-06 分册 §11 V1.1 完整修订版（主表＋明细表＋执行记录表、双维状态、30 项验收用例），但实测、正式评审与依赖闭合均未完成。

**注意**：各分册所有 DDL 均为设计草案，**未关闭事项已隔离，不得视为正式冻结结论，也不得直接执行**；BLOCK-INV-001～008 已全部 `CLOSED`（见 [STAGE-E-ACCEPTANCE-001](../02-业务总体设计/STAGE-E-ACCEPTANCE-001.md)），阶段 E 门禁已通过。DB-05 专项审查仍为「待修正项」，DB-06 依赖其闭合；DB-03 三项评审与 DB-04 专项复核结果仍是定稿输入。**本轮不进入 DB-07。**
