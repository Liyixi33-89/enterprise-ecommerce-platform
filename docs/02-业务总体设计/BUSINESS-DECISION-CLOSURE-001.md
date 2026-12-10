# BUSINESS-DECISION-CLOSURE-001 业务决策关闭记录

| 属性 | 内容 |
|---|---|
| 文档编号 | BUSINESS-DECISION-CLOSURE-001 |
| 阶段 | 阶段 B：业务决策关闭 |
| 状态 | `CONFIRMED`（决策已确认）；**非 `CLOSED`** |
| 日期 | 2026-12-10 |
| 关闭范围 | DEC-BIZ-005（库存扣减时点与口径）、DEC-BIZ-006（订单支付超时时间） |
| 确认依据 | 用户在阶段 A 后回复“继续”，确认按修正口径执行阶段 B；此前用户选择“整体认可，但有部分决策需要修改” |
| 边界原则 | **决策确认 ≠ 阻塞关闭**。DEC-BIZ-005/006 即使 `CONFIRMED`，BLOCK-INV-002/003 仍须等文档同步与验收证据齐全后才可 `CLOSED` |
| 前序文档 | [INVENTORY-DECISION-MAPPING-001](INVENTORY-DECISION-MAPPING-001.md)（阶段 A）；[DEC-INV-DECISIONS.md](DEC-INV-DECISIONS.md) 第 0.4／0.5 节 |

## 1. 修订前后依据（保留历史，不只改最终文字）

### 1.1 DEC-BIZ-005

| 项目 | 内容 |
|---|---|
| **修订前原文** | [DECISION-RECORDS.md](DECISION-RECORDS.md) 第 197 行：`DEC-BIZ-005 库存扣减时点 建议确定 支付成功后确认销售库存扣减，实物出库另记`；[BUSINESS-ARCHITECTURE.md](BUSINESS-ARCHITECTURE.md) 第 591 行同为“建议确定”。 |
| **治理指令中的建议** | “确认预占时销售库存账本的 `on_hand_qty` 和 `reserved_qty` 同时减少”“支付确认销售库存和预占库存同时减少”。 |
| **冲突登记** | CONF-GOV-001：该建议与 [AGENTS.md](../../AGENTS.md) 第 35 行“支付确认 `reserved→allocated`、出库 `total-q`、禁止双扣”及已确认的 0.4／0.5 口径冲突。 |
| **修订后正式内容** | 见第 2 章；核心修正为 `reserved -q，allocated +q，total 不变`，支付确认不减 `on_hand_qty`/`total_stock`。 |
| **修订原因** | 消除双扣红线冲突；与 DEC-INV-107／108 及库内 DEC-INV-001 保持一致。 |

### 1.2 DEC-BIZ-006

| 项目 | 内容 |
|---|---|
| **修订前原文** | DECISION-RECORDS.md 第 198 行：`DEC-BIZ-006 订单超时时间 待确认 暂定 30 分钟作为设计参数`；BUSINESS-ARCHITECTURE.md 第 592 行“待确认”；README.md 第 77 行“待确认”。 |
| **关联原文** | TRADE-001 第 935 行 DEC-TRADE-004“暂定 30 分钟”、第 938 行 DEC-TRADE-007“与订单支付超时统一配置”；ORDER-001 第 300 行“最终以 DEC-BIZ-006 的正式决策为准”、第 799 行 DEC-ORDER-006“待确认”。 |
| **修订后正式内容** | 见第 3 章；30 分钟作为**可配置默认值**正式确认，禁止硬编码。 |
| **修订原因** | 把“设计参数”升级为正式业务决策，明确配置权威归属与并发裁决规则。 |

## 2. DEC-BIZ-005 正式决策（CONFIRMED）

1. 用户下单成功后，库存中心预占销售库存：`available -q，reserved +q`，物理库存账本不变。
2. 支付中心是支付成功事实的权威来源；支付成功后库存中心基于可信事件 `PaymentSucceeded` 确认预占。
3. **确认预占时：`reserved_stock -q，allocated_stock +q`，`total_stock` 不变。**（`on_hand_qty/total_stock` 不在支付确认时减少——此即 CONF-GOV-001 的修正点。）
4. 仓库实际出库时：`allocated_stock -q，total_stock -q，sold_stock +q`；`total_stock` 全程只减一次；物理投影同步 `-q`。
5. 支付确认必须幂等：幂等依据为支付事实 ID + `reservation_no` + 操作唯一约束；重复支付事件不得重复扣减。
6. 支付成功与库存释放并发时，通过预占单状态 CAS 迁移裁决，只有一种终态可成功；冲突方进入 `EXCEPTION` 异常协调，不直接重扣或重复释放。
7. 已确认占用不得走普通释放接口；已支付未出库取消须经审批/退款策略后 `allocated -q，available +q`，或走售后冲销。
8. 关联决策：DEC-INV-107（原草案 007）、DEC-INV-108（原草案 008，业务区分确认/双写账本否决）、库内 DEC-INV-001（库存公式纳入 allocated，仍 `PROPOSED`，须在阶段 C 关闭）。

## 3. DEC-BIZ-006 正式决策（CONFIRMED）

1. 首期默认支付超时时间为 **30 分钟**。
2. 30 分钟是**可配置默认值**，不写死在业务代码、数据库 DDL 或表结构中；变更须走正式决策。
3. 库存预占有效期与订单支付超时时间保持一致；配置权威归交易/订单业务规则统一管理，库存中心只保存预占截止时间，不维护另一套冲突配置。
4. 创建预占单时保存实际截止时间（本文记为 `expires_at`；库内 DB-03 草案字段 `expire_time` 的命名在阶段 D 统一），配置修改不得影响历史预占单。
5. 支付成功与超时释放并发时，通过预占单状态机 + 数据库事务 CAS 保证只能成功完成一种终态迁移。
6. 超时任务只表示“需要检查”：先向支付中心核实支付结果，未知则继续查单、不得释放；明确未支付后才在事务内 CAS 释放预占 + 锁券 + 关闭订单，并写流水与结果。
7. 超时后必须经过明确的关闭及释放流程，不能仅依靠定时任务直接修改库存数量。
8. 关联决策：DEC-INV-106（原草案 006）、DEC-TRADE-004／007、DEC-ORDER-006；库内 DEC-INV-004（预占有效期配置，仍 `PROPOSED`）。

## 4. 决策状态流转

| 决策 | 修订前状态 | 本次状态 | 后续状态条件 |
|---|---|---|---|
| DEC-BIZ-005 | `PROPOSED`（建议确定） | `CONFIRMED` | 待 BUSINESS-ARCHITECTURE、ORDER-001、INVENTORY-001、README 引用同步并经业务一致性审查后 `CLOSED` |
| DEC-BIZ-006 | `PROPOSED`（待确认） | `CONFIRMED` | 同上，并同步 TRADE-001 DEC-TRADE-004／007 与 ORDER-001 DEC-ORDER-006 |

## 5. 影响引用与同步要求（阶段 D 执行，本阶段不改）

| 文档 | 位置 | 同步内容 |
|---|---|---|
| DECISION-RECORDS.md | 第 197／198 行、§七 | 状态改为 `CONFIRMED`，保留修订前原文与本记录链接 |
| BUSINESS-ARCHITECTURE.md | 第 591／592 行及第 6 章 | 库存状态同步、30 分钟配置表述 |
| TRADE-001 | 第 935／938 行 | DEC-TRADE-004／007 与本决策对齐 |
| ORDER-001 | 第 300／799 行 | DEC-ORDER-006 与本决策对齐 |
| INVENTORY-001 | 第 51／54 行 | 关联说明改为已确认决策 |
| README.md | 第 76／77 行 | OPEN 表状态更新，保留修订前记录 |
| INVENTORY-DB-001 设计 | DB-02／DB-03 章节 | 扣减口径与 `expires_at` 字段命名复核 |

## 6. 阻塞关闭状态（阶段 E 已关闭）

| 阻塞 | 关闭条件 | 当前 |
|---|---|---|
| BLOCK-INV-002（DEC-BIZ-005） | 正式决策 `CLOSED`（含文档同步与验收证据） | **OPEN**：本次仅 `CONFIRMED` |
| BLOCK-INV-003（DEC-BIZ-006） | 正式决策 `CLOSED`（含文档同步与验收证据） | **OPEN**：本次仅 `CONFIRMED` |

> 本文记录“决策确认”。阶段 D 文档同步与阶段 E 验收证据已齐全，对应阻塞已于 2026-12-10 由项目负责人签署关闭，见 [STAGE-E-ACCEPTANCE-001](STAGE-E-ACCEPTANCE-001.md)。`verify_docs.py` 的 PASS 仅证明文档结构，不构成决策关闭依据。
