# INVENTORY-DECISION-MAPPING-001 库存中心决策编号治理表

| 属性 | 内容 |
|---|---|
| 文档编号 | INVENTORY-DECISION-MAPPING-001 |
| 阶段 | 阶段 A：决策编号治理 |
| 状态 | `PROPOSED`（待用户确认后生效） |
| 日期 | 2026-12-10 |
| 前置阻塞 | BLOCK-INV-001（DEC-INV 两套编号冲突） |
| 治理原则 | 保留库内原始 6 项编号；后续 16 项整体迁移至 `DEC-INV-101～116`；**编号迁移不等于重新做业务决策** |
| 边界 | 本文只做编号映射与引用登记；不关闭任何决策、不修订业务文档、不生成 DDL |

## 1. 治理结论（建议）

1. **原始 6 项**保留 `DEC-INV-001～006`，编号不变，状态仍为待确认（`PROPOSED`）。
2. **后续 16 项**整体迁移为 `DEC-INV-101～116`，保留原决策内容、确认记录与历史依据；状态记为 `CONFIRMED`，但因编号刚迁移，**在阶段 D 完成引用切换前不得作为无歧义的正式引用**。
3. 旧编号（草案 `DEC-INV-001～016`）只保留在本表与历史文档中，**不再作为新的正式引用**。
4. 所有引用切换在阶段 D（`INVENTORY-DOC-SYNC-001`）统一执行；阶段 A 只登记，不改写业务文档。

## 2. 编号冲突矩阵（001～006 同号异义）

| 编号 | 库内原始含义 | 后续草案含义 | 处置 |
|---|---|---|---|
| DEC-INV-001 | 库存公式纳入 `allocated`（P0） | 库存归属模型 | 库内保留 001；草案迁 101 |
| DEC-INV-002 | Saga 编排 vs 同库事务边界 | 库存账户唯一维度 | 库内保留 002；草案迁 102 |
| DEC-INV-003 | 单行拆多仓／多履约单 | 库存数量模型 | 库内保留 003；草案迁 103 |
| DEC-INV-004 | 预占有效期配置 | 可售库存计算 | 库内保留 004；草案迁 104 |
| DEC-INV-005 | 寄售／第三方仓所有权 | 多 SKU 原子预占 | 库内保留 005；草案迁 105 |
| DEC-INV-006 | 库存流水保留周期与归档 | 预占有效期 | 库内保留 006；草案迁 106 |

> 特别注意：`DEC-INV-003` 与 `DEC-INV-006` 的语义冲突最危险——不得以“DEC-INV-003 已冻结”“DEC-INV-006 已吸收”这类表述掩盖两项不同决策。

## 3. 正式治理表

字段定义：`legacy_decision_id`（原编号）、`canonical_decision_id`（统一编号）、`decision_title`（决策标题）、`decision_status`（状态）、`decision_source`（原始依据）、`referenced_documents`（被引用文档）、`migration_reason`（迁移原因）、`migration_date`（迁移日期）。

### 3.1 库内原始 6 项（编号保留）

| legacy | canonical | decision_title | decision_status | decision_source | referenced_documents | migration_reason | migration_date |
|---|---|---|---|---|---|---|---|
| DEC-INV-001 | DEC-INV-001（不变） | 库存公式纳入 allocated（P0） | `PROPOSED` 待确认 | INVENTORY-001 第 14 章第 384 行 | INVENTORY-001、INVENTORY-DB-001 | 原始编号，保留 | 2026-12-10 |
| DEC-INV-002 | DEC-INV-002（不变） | Saga 编排 vs 同库事务边界 | `PROPOSED` 待确认 | INVENTORY-001 第 14 章第 385 行 | INVENTORY-001、TRADE-001 | 原始编号，保留 | 2026-12-10 |
| DEC-INV-003 | DEC-INV-003（不变） | 单行拆多仓／多履约单 | `CONFIRMED`（2026-12-10，见 [INVENTORY-DECISION-CLOSURE-002](INVENTORY-DECISION-CLOSURE-002.md)；非 CLOSED） | INVENTORY-001 第 7.3 节第 231 行、第 14 章第 386 行 | INVENTORY-001、DB-001 设计 | 原始编号，保留；与草案 003 冲突 | 2026-12-10 |
| DEC-INV-004 | DEC-INV-004（不变） | 预占有效期配置 | `PROPOSED` 待确认 | INVENTORY-001 第 14 章第 387 行 | INVENTORY-001、TRADE-001 | 原始编号，保留 | 2026-12-10 |
| DEC-INV-005 | DEC-INV-005（不变） | 寄售／第三方仓所有权 | `PROPOSED` 待确认 | INVENTORY-001 第 14 章第 388 行 | INVENTORY-001 | 原始编号，保留 | 2026-12-10 |
| DEC-INV-006 | DEC-INV-006（不变） | 库存流水保留周期与归档 | `CONFIRMED`（2026-12-10，见 [INVENTORY-DECISION-CLOSURE-002](INVENTORY-DECISION-CLOSURE-002.md)；非 CLOSED；具体归档周期仍 PROPOSED） | INVENTORY-001 第 14 章第 389 行、第 9.1 节第 257 行 | INVENTORY-001、DB-001 设计 | 原始编号，保留；与草案 006 冲突 | 2026-12-10 |

### 3.2 后续 16 项（整体迁移 101～116）

迁移原因统一为：“与库内原始 DEC-INV-001～006 编号冲突，保留原决策内容与确认依据，仅重编标识以保证引用唯一”。迁移日期统一为 2026-12-10。

| legacy | canonical | decision_title（正式裁决内容） | decision_status | decision_source | referenced_documents |
|---|---|---|---|---|---|
| 草案-001 | DEC-INV-101 | 库存归属模型：按 `owner_entity_id` / `PLATFORM_SELF` 隔离 | `CONFIRMED` | DEC-INV-DECISIONS 第 2 章 001；用户确认选项② | DEC-INV-DECISIONS、DECISION-RECORDS、DB-001 设计 |
| 草案-002 | DEC-INV-102 | 库存账户唯一维度：`(tenant_id, owner_entity_id, warehouse_id, sku_id, stock_status)` | `CONFIRMED` | 同上 002 | 同上、INVENTORY-DB-001 |
| 草案-003 | DEC-INV-103 | 库存数量模型：**否决草案 on_hand 模型**，按基线修正为 `total/available/reserved/allocated/locked/sold` | `CONFIRMED` | 同上 003 | 同上、AGENTS.md 第 35 行 |
| 草案-004 | DEC-INV-104 | 可售库存计算：`available = total - reserved - allocated - locked`，生成列不独立可写 | `CONFIRMED` | 同上 004 | 同上、INVENTORY-DB-001 |
| 草案-005 | DEC-INV-105 | 多 SKU 原子预占：全量成功或全量失败 | `CONFIRMED` | 同上 005 | 同上、TRADE-001 |
| 草案-006 | DEC-INV-106 | 预占有效期：机制冻结；30 分钟数值已吸收，正式关闭记录待形成 | `CONFIRMED`（数值待关闭记录） | 同上 006；用户处置结果 | 同上、DEC-BIZ-006 关闭记录（待形成） |
| 草案-007 | DEC-INV-107 | 库存确认时机：`reserved -q，allocated +q`，`total` 不变；时点确认、动作修正 | `CONFIRMED` | 同上 007 | 同上、DEC-BIZ-005 关闭记录（待形成） |
| 草案-008 | DEC-INV-108 | 实物库存账本：业务区分确认，双写权威账本否决；单一权威账本 + 只读投影 | `CONFIRMED` | 同上 008、PREM-001 | 同上、AGENTS.md 第 35 行 |
| 草案-009 | DEC-INV-109 | 多仓分配：首期指定仓／商家指定仓／库存充足优先 | `CONFIRMED` | 同上 009 | 同上、DEC-BIZ-007 |
| 草案-010 | DEC-INV-110 | 部分预占：全量预占确认；单明细多仓粒度 OPEN | `CONFIRMED`（粒度待关闭） | 同上 010 | 同上、库内 DEC-INV-003 |
| 草案-011 | DEC-INV-111 | 库存并发控制：MySQL 条件更新 + 事务 + 唯一约束 + 幂等 | `CONFIRMED` | 同上 011 | 同上、TRADE-001 |
| 草案-012 | DEC-INV-112 | Redis 定位：缓存／限流／热点保护，不作权威账本 | `CONFIRMED` | 同上 012 | 同上、README |
| 草案-013 | DEC-INV-113 | 库存流水：只追加；保留周期与归档 OPEN | `CONFIRMED`（归档待关闭） | 同上 013 | 同上、库内 DEC-INV-006 |
| 草案-014 | DEC-INV-114 | 库存异常修复：业务单据 + 补偿流水，禁止直接改库 | `CONFIRMED` | 同上 014 | 同上 |
| 草案-015 | DEC-INV-115 | 退货库存处理：仓库验收后按良品／残次入库，`sold` 不倒减 | `CONFIRMED` | 同上 015 | 同上、AFTERSALE-001 |
| 草案-016 | DEC-INV-116 | 首期批次库存：SKU 级管理，预留扩展，不实现 FEFO | `CONFIRMED` | 同上 016 | 同上 |

> `decision_source` 列中“DEC-INV-DECISIONS 第 2 章 xxx”指用户提交草案决策在正式记录中的裁决条目；迁移后**内容不变**，只更换编号。

## 4. 受影响引用清单（基于全文检索，158 处 DEC-INV 匹配）

| 文件 | 位置 | 引用性质 | 阶段 D 处理动作 |
|---|---|---|---|
| [README.md](../../README.md) | 第 26 行 | 16 项决策记录索引标题 | 标题改为 `DEC-INV-101～116`，链接不变 |
| [DECISION-RECORDS.md](DECISION-RECORDS.md) | 第 402、408–423 行（§七） | 16 项索引表 | 表内 16 个编号整体替换为 101～116；第 429 行库内 003／006 保持原编号 |
| [DEC-INV-DECISIONS.md](DEC-INV-DECISIONS.md) | 全文多处（第 1、10、14、26–41、69–72、99–104、209–412 行等） | 主体决策记录 | 全文系统性替换：标题、对照表、裁决表、映射表、验收映射中的草案编号改为 101～116；历史迁移说明保留旧编号 |
| [INVENTORY-001-库存中心PRD.md](../03-核心业务中心PRD/INVENTORY-001-库存中心PRD.md) | 第 45、52–55、231、384–389、391、395 行 | 原始 6 项为主，含 16 项交叉提示 | 原始 6 项保持 001～006；第 391 行提示中的“16 项”改为 101～116 |
| [INVENTORY-DB-001-设计提纲.md](../05-数据库设计/INVENTORY-DB-001-设计提纲.md) | 第 161、171、172 行 | 库内 003／006 引用 | 保持原编号；补充新编号说明 |
| [INVENTORY-DB-001-库存中心数据库设计.md](../05-数据库设计/INVENTORY-DB-001-库存中心数据库设计.md) | 第 27、28、42、43、112–124、178、282、370 行 | 草案编号与库内编号混用 | 草案编号统一换为 101／102／103／104／107／111／113／114／115／116；库内 003／006 保持原编号 |
| TRADE-001、ORDER-001、BUSINESS-ARCHITECTURE、PROJECT-OVERVIEW | 无直接 DEC-INV 引用 | — | 在阶段 D 同步公式时新增引用须使用 canonical 编号 |

## 5. 迁移规则

1. **生效前提**：本表经用户确认，状态由 `PROPOSED` 转为 `CONFIRMED` 后生效。
2. **新引用规则**：自生效之日起，所有新文档与修订一律使用 `canonical_decision_id`；`legacy_decision_id` 仅出现在历史记录与本治理表。
3. **引用格式**：`DEC-INV-101`（统一编号），禁止再写“DEC-INV-001（草案）”“DEC-INV(库内)-003”等临时写法。
4. **编号迁移 ≠ 业务决策**：16 项的裁决内容、确认方式、历史依据全部保留；本表不改变任何业务结论。
5. **阶段 D 执行顺序**：先替换主体决策记录，再替换索引与数据库设计，最后校验全库无旧编号新引用。
6. **验收**：替换后 `grep DEC-INV-001` 等旧编号仅命中历史迁移记录与原始 6 项；`verify_docs.py` 通过；另需独立业务一致性审查（PASS 仅证明结构）。

## 6. 治理过程中的冲突登记 CONF-GOV-001

治理指令中给出的 **DEC-BIZ-005 建议决策内容**仍包含“确认预占时 `on_hand_qty` 和 `reserved_qty` 同时减少”“支付确认销售库存和预占库存同时减少”，并要求统一采用 `available = on_hand - reserved - unavailable`。

该表述与 AGENTS.md 第 35 行“支付确认 `reserved→allocated`、出库 `total-q`、禁止双扣”及已确认的 0.4／0.5 口径冲突，也与此前登记并获用户确认的 PREM-001 相悖。

**处置**：登记为冲突，**不在阶段 A 处理**；阶段 B 提交 DEC-BIZ-005 正式决策前必须按冻结口径修正为 `reserved -q，allocated +q（total 不变）`。若用户坚持采纳草案口径，须书面覆盖 AGENTS.md 第 35 行并新开正式决策记录，同时同步全部引用。

## 7. 状态定义（后续统一使用）

| 状态 | 含义 |
|---|---|
| `PROPOSED` | 提出方案，尚未确认 |
| `CONFIRMED` | 决策已获得正式确认 |
| `CLOSED` | 决策记录、影响同步、验收证据均完成 |
| `SUPERSEDED` | 已被新决策替代，保留历史记录 |

不再使用“已吸收”“已处理”“已同步”作为决策关闭状态。

**治理表修订记录（2026-12-10，阶段 C）**：原始 DEC-INV-003 与 DEC-INV-006 的 `decision_status` 由 `PROPOSED` 更新为 `CONFIRMED`，依据 [INVENTORY-DECISION-CLOSURE-002](INVENTORY-DECISION-CLOSURE-002.md)；两者仍非 `CLOSED`，对应 BLOCK-INV-004／005 仍为 OPEN。其余行状态不变。

> 本文为阶段 A 产物草案，`PROPOSED` 状态；尚未修改任何业务文档，未关闭任何阻塞，未生成 DDL。`verify_docs.py` 的 PASS 仅为文档结构检查结果，不能作为业务决策关闭依据。
