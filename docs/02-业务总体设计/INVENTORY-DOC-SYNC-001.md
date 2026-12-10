# INVENTORY-DOC-SYNC-001 库存文档一致性修订记录

| 属性 | 内容 |
|---|---|
| 文档编号 | INVENTORY-DOC-SYNC-001 |
| 阶段 | 阶段 D：文档一致性修订与引用切换 |
| 状态 | `CONFIRMED`（修订已执行）；阻塞关闭仍待阶段 E 验收 |
| 日期 | 2026-12-10 |
| 修订范围 | BUSINESS-ARCHITECTURE、ORDER-001、PROJECT-OVERVIEW；以及全库 DEC-INV 引用切换 |
| 依据 | [INVENTORY-DECISION-MAPPING-001](INVENTORY-DECISION-MAPPING-001.md)、[BUSINESS-DECISION-CLOSURE-001](BUSINESS-DECISION-CLOSURE-001.md)、[INVENTORY-DECISION-CLOSURE-002](INVENTORY-DECISION-CLOSURE-002.md)、[DEC-INV-DECISIONS.md](DEC-INV-DECISIONS.md) 第 0.4／0.5 节、[AGENTS.md](../../AGENTS.md) 第 35 行 |

## 1. 公式口径冲突登记（CONF-GOV-001 续）

阶段 D 指令中给出的“统一表述”为：

```
available_qty = on_hand_qty - reserved_qty - unavailable_qty
支付确认：销售库存和预占库存同时减少
实际出库：销售库存不变，物理在库减少
```

该表述与 AGENTS.md 第 35 行“支付确认 `reserved→allocated`、出库 `total-q`、`available = total - reserved - allocated - locked`，禁止双扣”及已确认的 0.4／0.5 口径冲突，属于此前已登记并获用户确认处置的 CONF-GOV-001 / PREM-001 情形。

**本次处置**：**不按指令中的旧模型修订**，按已确认口径统一为：

```
available = total - reserved - allocated - locked
支付确认：reserved -q，allocated +q，total 不变
仓库出库：allocated -q，total -q，sold +q；物理投影 -q
```

理由：若采用指令口径，等于撤销阶段 B 已 `CONFIRMED` 的 DEC-BIZ-005，并把被否决的“支付扣销售账本、出库扣物理账本”重新写回核心文档，违反不可破坏基线。如需变更，须书面覆盖 AGENTS.md 第 35 行并新开正式决策。

## 2. 三份文档修订（保留修订前后依据）

### 2.1 BUSINESS-ARCHITECTURE

| 项目 | 内容 |
|---|---|
| 文件与位置 | [BUSINESS-ARCHITECTURE.md](BUSINESS-ARCHITECTURE.md) 第 6.1 节字段表与公式、第 6.2 节操作表与说明、第 6.3 节末 |
| **修订前** | 字段 `on_hand_qty`（释义“实物库存”）、`reserved_qty`、`unavailable_qty`、`available_qty`；公式 `available = onHand - reserved - unavailable`；操作表“确认扣减 2 → 可售 0、预占 -2、实物 -2” |
| **修订后** | 字段 `total/reserved/allocated/locked/sold/available`；公式 `available = total - reserved - allocated - locked`；操作表补充“下单预占／支付确认／拣货锁定／实际出库／取消释放”五类，支付确认不减 `total`，出库才减 `total`；明确物理账本独立维护 |
| 依据留存 | 该文档第 6.3 节末新增“修订记录”段，逐条保留修订前原文与修订原因 |

### 2.2 ORDER-001

| 项目 | 内容 |
|---|---|
| 文件与位置 | [ORDER-001-订单中心PRD.md](../03-核心业务中心PRD/ORDER-001-订单中心PRD.md) 第 14 章（原第 841–846 行附近） |
| **修订前** | “可售库存 = 实物库存 - 已预占库存 - 不可售库存”；“支付成功后的销售库存扣减，不等于仓库实际出库” |
| **修订后** | “可售库存 = 销售账本总量 - 已预占 - 已支付待出库 - 锁定/不可售，即 `available = total - reserved - allocated - locked`”；保留并强化“支付确认不等于实际出库”表述，明确支付只转占用、出库才减 `total` |
| 依据留存 | 同章节新增“修订记录”段，保留旧公式原文与修订原因 |

### 2.3 PROJECT-OVERVIEW

| 项目 | 内容 |
|---|---|
| 文件与位置 | [PROJECT-OVERVIEW.md](../01-项目总体规划/PROJECT-OVERVIEW.md) 库存类型定义与基本关系（原第 480–491 行） |
| **修订前** | “实际库存＝仓库实际持有数量；锁定库存＝已被订单预占的数量”；“可售库存 = 实际库存 - 锁定库存 - 不可售库存” |
| **修订后** | 销售账本字段重新定义（`total/reserved/allocated/locked/available/sold`），物理在库独立；公式改为 `available = total - reserved - allocated - locked` |
| 依据留存 | 同章节新增“修订记录”段，保留旧表述原文与修订原因 |

## 3. 决策编号引用切换

### 3.1 切换规则

- 草案 16 项：`DEC-INV-001～016` → `DEC-INV-101～116`。
- 库内原始 6 项：`DEC-INV-001～006` 保持不变。
- `DEC-INV(草案)-NNN` 前缀写法统一改为 canonical 编号。
- 简写列表仅在 `DEC-INV-101～116` 同一系列内保留（如“DEC-INV-103／104／107／108”，因库内编号仅 001～006，不会产生裸编号歧义）；跨系列或指向库内编号时一律写全 canonical 编号，`004` 这类裸旧草案编号必须展开，避免被误读为库内 `DEC-INV-004`。
- 旧编号仅保留在 [INVENTORY-DECISION-MAPPING-001](INVENTORY-DECISION-MAPPING-001.md) 的 `legacy_decision_id` 列与历史迁移说明中。

### 3.2 实际执行

| 文件 | 处理 |
|---|---|
| README.md | 索引标题改为 `DEC-INV-101～116 正式决策记录` |
| DECISION-RECORDS.md | §七 索引表 16 行改为 101～116；库内 003／006 保持原编号；同步阶段 B／C／D 状态说明（含 DDL 前阻塞项清单的当前状态） |
| DEC-INV-DECISIONS.md | 全文系统性切换：标题、评审对象、0.2 对照表、0.3～0.5、1.1、第 2 章 16 个小节标题、第 3 章映射表、第 5 章验收映射、第 6 章冲突登记，全部改为 101～116；库内原始编号保持；收尾核对时补正 §3 映射表遗留的裸草案编号，并更新文首“替换将在阶段 D 执行”的过期说明 |
| INVENTORY-001 | 草案范围提示改为 `DEC-INV-101～116`；本表 001～006 不变 |
| INVENTORY-DB-001 设计 | 字段决策引用、表清单、DB-03 章节引用全部切换；库内 003／006 不变 |
| 设计提纲 | 仅含库内 003／006，保持不变 |

执行方式：guarded 脚本批量迁移 + 三轮针对性修正，已通过全文检索核对简写列表与被误改的库内编号。

**第三轮收尾核对（阶段 D 交付前）**：

| 位置 | 遗留问题 | 处理 |
|---|---|---|
| DEC-INV-DECISIONS.md 第 3 章映射表 | 裸草案编号 `004／011／008／012／014／016` 未随切换转换，会被误读为库内 `DEC-INV-004` 等 | 全部展开为 `DEC-INV-104／111／108／112／114／116`，与第 2 章逐项决策编号一致 |
| DEC-INV-DECISIONS.md 文首提示 | 仍写“全文编号替换将在阶段 D 统一执行”“此前不得作为正式引用”，与已执行的切换矛盾 | 改为“阶段 D 已执行完毕、现为 canonical 正式引用”，旧编号仅存治理表历史列 |
| DECISION-RECORDS.md §七阻塞项清单 | 仍写“须建立编号映射表”“DEC-BIZ-005／006 均未关闭”“旧公式原文仍在”，与阶段 A～D 结果矛盾 | 逐项同步为已治理／已 `CONFIRMED`／阶段 D 已修订，均标注待阶段 E 验收 |
| 本文 §3.1 简写规则 | 原文声称简写列表“全部展开”，与实际（101～116 系列内保留简写）不符 | 修订为“系列内可保留、跨系列写全”，并以本轮补正的裸旧草案编号为反例 |

第三轮仅修正引用编号与过期状态描述，不改动任何决策结论、公式口径或阻塞的 OPEN 判定。

## 4. 阻塞状态（仍为 OPEN，待阶段 E）

| 阻塞 | 关闭条件 | 当前 |
|---|---|---|
| BLOCK-INV-001 | 编号治理表完成，所有新引用唯一 | 文档引用已切换，待阶段 E 验收 |
| BLOCK-INV-002／003 | DEC-BIZ-005／006 正式决策 CLOSED | 已 `CONFIRMED`，待验收 |
| BLOCK-INV-004／005 | 库内 DEC-INV-003／006 正式关闭 | 已 `CONFIRMED`，待验收 |
| BLOCK-INV-006／007 | BUSINESS-ARCHITECTURE、ORDER-001 旧公式修订并核对 | 修订已执行，待阶段 E 核对 |
| BLOCK-INV-008 | PROJECT-OVERVIEW 旧公式修订并核对 | 修订已执行，待阶段 E 核对 |

> 本文完成的是“修订执行与引用切换”，不是阻塞关闭。`verify_docs.py` 的 PASS 仅证明文档结构与链接有效，不能作为业务一致性或决策关闭依据。

## 5. 下一步

阶段 E：产出 `INVENTORY-DB-BLOCKER-CLOSURE-001`，对 BLOCK-INV-001～008 逐项验收并保存关闭证据；全部通过后，阶段 F 恢复 DB-03～DB-10 的设计与复核。
