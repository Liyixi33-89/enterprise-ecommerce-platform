# INVENTORY-DB-BLOCKER-CLOSURE-001 阶段 E 阻塞验收记录

| 属性 | 内容 |
|---|---|
| 文档编号 | INVENTORY-DB-BLOCKER-CLOSURE-001 |
| 阶段 | 阶段 E：**DB-05 开始前的强制门禁** |
| 日期 | 2026-12-10 |
| 验收范围 | BLOCK-INV-001～008 逐项验收；DB-03 三项评审登记；DB-04 复核登记 |
| 当前结论 | **8／8 项 CLOSED；阶段 E 门禁已通过；DB-05 解锁**；正式签署与逐项关闭记录见 [STAGE-E-ACCEPTANCE-001](STAGE-E-ACCEPTANCE-001.md) |
| 依据 | [DEC-INV-DECISIONS](DEC-INV-DECISIONS.md) 第 1.2 节；[BUSINESS-DECISION-CLOSURE-001](BUSINESS-DECISION-CLOSURE-001.md)；[INVENTORY-DECISION-CLOSURE-002](INVENTORY-DECISION-CLOSURE-002.md)；[INVENTORY-DOC-SYNC-001](INVENTORY-DOC-SYNC-001.md)；[AGENTS.md](../../AGENTS.md) |
| 正式验收入口 | 本文为验收底稿；八项阻塞的正式验收、签署与关闭记录统一登记于 [STAGE-E-ACCEPTANCE-001](STAGE-E-ACCEPTANCE-001.md) |

## 1. 门禁登记（执行口径调整）

本轮起将阶段 E 设为 **`inv_stock_ledger`（DB-05）开始前的强制门禁**：门禁未通过时，不设计 DB-05，也不继续扩展后续表设计。**该门禁已于 2026-12-10 由项目负责人签署通过，正式结论见 [STAGE-E-ACCEPTANCE-001](STAGE-E-ACCEPTANCE-001.md)。**

**调整后的执行顺序（必须串行，不得跳步）**：

1. **阶段 E：阻塞验收** — BLOCK-INV-001～008 逐项核查原始文档、形成正式修订及关闭证据。
2. **DB-03：专项评审** — 定论 `uk_trade_no`、DB03-R-008、DB03-R-005，并回修 DB-03 设计。
3. **DB-04：专项复核** — 复核多仓明细模型、数量一致性与 DB-03 状态变更规则是否与评审结论一致。
4. **阶段 E 验收复核** — 重新检查八项阻塞是否真正关闭，核对文档引用与验证证据。
5. **DB-05：正式开始** — 仅在前置门禁全部通过后设计 `inv_stock_ledger`。

**当前状态登记（含与仓库实况核对后的更正）**：

| 工作项 | 登记状态 | 仓库实况核对 |
|---|---|---|
| DB-03 初稿 | 已完成，待专项评审 | 属实：[INVENTORY-DB-001](../../docs/05-数据库设计/INVENTORY-DB-001-库存中心数据库设计.md) 第 7 章 |
| DB-04 初稿 | 用户登记“已完成，待专项复核” | **已更正**：草案已整合为 [INVENTORY-DB-001](../../docs/05-数据库设计/INVENTORY-DB-001-库存中心数据库设计.md) 第 8 章（含 CONF-DB-003 冲突登记、28 项验收用例、8 项待确认）。但“已完成”不等于“已复核”，步骤 3 仍须在阶段 E 与 DB-03 评审通过后才可执行 |
| BLOCK-INV-001～008 | 均未正式关闭 | 属实，见本文第 3 章 |
| DB-03 三项评审 | 待定论 | 属实，见本文第 4 章 |
| DB-05 | 已解锁 | 阶段 E 门禁已通过，可启动 `inv_stock_ledger` 设计；本文仍不产出 DB-05 内容 |

## 2. 验收原则与判定标准

**验收原则**：

- 有决策记录，不等于已关闭。
- 有设计草案，不等于已实施。
- 有编号映射，不等于编号治理正式生效。
- `verify_docs.py PASS` 不等于业务决策正确。
- 每项必须具备：**原文依据、修订记录、影响引用、关闭条件、验收证据**。

**判定标准**：五项要素齐备 **且** 关闭条件中要求的评审／验收签署存在，才可标记 `CLOSED`；任一缺失即为 `OPEN`。`CONFIRMED`（含 `PROPOSED`）一律不构成 `CLOSED`。本文不对任何缺证据项作关闭标记。

## 3. BLOCK-INV-001～008 逐项验收

### BLOCK-INV-001　DEC-INV 编号冲突

| 要素 | 内容 |
|---|---|
| 原文依据 | [INVENTORY-001](../../docs/03-核心业务中心PRD/INVENTORY-001-库存中心PRD.md) 第 14 章：库内 `DEC-INV-001～006` 与用户草案 `DEC-INV-001～016` 同号异义；[DEC-INV-DECISIONS](DEC-INV-DECISIONS.md) 1.2 BLOCK-INV-001 |
| 修订记录 | 阶段 A：[INVENTORY-DECISION-MAPPING-001](INVENTORY-DECISION-MAPPING-001.md) 建立映射表（原始 6 项保留 001～006，草案 16 项迁 101～116）；阶段 D：[INVENTORY-DOC-SYNC-001](INVENTORY-DOC-SYNC-001.md) 第 3 章全库引用切换 + 第三轮补正裸草案编号；本轮同步 DECISION-RECORDS §七、README 索引 |
| 影响引用 | README、DECISION-RECORDS、DEC-INV-DECISIONS、INVENTORY-001、INVENTORY-DB-001、设计提纲 |
| 关闭条件 | 评审会通过映射表 → 全文档引用同步 → `verify_docs.py` 通过 → 两套编号不再混用 |
| 验收证据 | `verify_docs.py` PASS（24 份文档、87 个本地链接）；全文检索未见裸草案编号误用；映射表文件存在 |
| 缺口 | 映射表状态仍为 `PROPOSED`，**无评审会通过记录／正式生效签署**；关闭条件第一项未满足 |
| **结论** | **未关闭（OPEN）** |

### BLOCK-INV-002　DEC-BIZ-005

| 要素 | 内容 |
|---|---|
| 原文依据 | DECISION-RECORDS 第 197 行原为“建议确定｜支付成功后确认销售库存扣减”；BUSINESS-ARCHITECTURE 决策表原为“建议确定”；INVENTORY-001 §0.2 原为“建议确定” |
| 修订记录 | 阶段 B：[BUSINESS-DECISION-CLOSURE-001](BUSINESS-DECISION-CLOSURE-001.md) §2 `CONFIRMED`；本轮同步 BUSINESS-ARCHITECTURE 决策表、INVENTORY-001 §0.2、DECISION-RECORDS §三、INVENTORY-DB-001 §3 |
| 影响引用 | DECISION-RECORDS、BUSINESS-ARCHITECTURE、INVENTORY-001、README、INVENTORY-DB-001、DEC-INV-107／108 |
| 关闭条件 | 正式决策 `CLOSED`（含文档同步与验收证据） |
| 验收证据 | 正式决策记录含修订前原文／修订后内容／依据／影响引用；引用状态已同步；验收用例 DB02-AT-006／007 覆盖 `allocated` 转换 |
| 缺口 | 决策状态仍为 `CONFIRMED`（非 `CLOSED`）；无业务一致性审查／验收签署；未逐件核对所有下游 PRD 引用 |
| **结论** | **未关闭（OPEN）** |

### BLOCK-INV-003　DEC-BIZ-006

| 要素 | 内容 |
|---|---|
| 原文依据 | DECISION-RECORDS 第 198 行“待确认｜暂定 30 分钟”；BUSINESS-ARCHITECTURE 决策表“待确认”；TRADE-001 DEC-TRADE-004“暂定 30 分钟”、DEC-TRADE-007“统一配置”；ORDER-001 第 300 行与 DEC-ORDER-006“待确认” |
| 修订记录 | 阶段 B：[BUSINESS-DECISION-CLOSURE-001](BUSINESS-DECISION-CLOSURE-001.md) §3 `CONFIRMED`（首期默认 30 分钟为可配置值、不硬编码）；本轮同步 BUSINESS-ARCHITECTURE、TRADE-001 DEC-TRADE-004／007、ORDER-001 第 300 行与 DEC-ORDER-006、DECISION-RECORDS §七 DEC-INV-106、INVENTORY-DB-001 §3 |
| 影响引用 | DECISION-RECORDS、BUSINESS-ARCHITECTURE、TRADE-001、ORDER-001、INVENTORY-DB-001、README |
| 关闭条件 | 正式决策记录 + 配置归属明确 + 禁止在 DDL／代码中硬编码 + `CLOSED` |
| 验收证据 | 决策记录与五处引用同步；DB-03 仅存 `expire_time`，表结构无 30 分钟常量（DB03-AT-022） |
| 缺口 | 决策状态仍为 `CONFIRMED`（非 `CLOSED`）；无验收签署；配置中心的落地实现尚未进入实施阶段，无法验证“未硬编码” |
| **结论** | **未关闭（OPEN）** |

### BLOCK-INV-004　原始 DEC-INV-003（单明细多仓）

| 要素 | 内容 |
|---|---|
| 原文依据 | INVENTORY-001 第 231／386 行“单行拆多仓/多履约单｜待确认”；DEC-INV-DECISIONS 1.2 BLOCK-INV-004 |
| 修订记录 | 阶段 C：[INVENTORY-DECISION-CLOSURE-002](INVENTORY-DECISION-CLOSURE-002.md) §2 三层次 `CONFIRMED`（首期开放受控一明细多仓，限定已冻结的指定仓／商家指定仓／库存充足优先，不开放自动拆仓算法）；本轮同步 INVENTORY-001 §14 状态行 |
| 影响引用 | INVENTORY-001、DEC-INV-DECISIONS §3、INVENTORY-DB-001 §2／§3／§7 |
| 关闭条件 | 正式结论形成 + DDL 是否固化多仓拆分明确 |
| 验收证据 | 阶段 C 决策记录；INVENTORY-001 状态行已同步；DB-03 主表支持一条预占单含多明细 |
| 缺口 | 状态仍为 `CONFIRMED`（非 `CLOSED`）；DB-04 初稿已整合为 [INVENTORY-DB-001](../../docs/05-数据库设计/INVENTORY-DB-001-库存中心数据库设计.md) 第 8 章，但**专项复核未启动、DDL 未在目标 MySQL 执行验证**，多仓拆分“是否固化”仍无正式结论；无验收签署 |
| **结论** | **未关闭（OPEN）** |

### BLOCK-INV-005　原始 DEC-INV-006（流水归档）

| 要素 | 内容 |
|---|---|
| 原文依据 | INVENTORY-001 第 257／389 行“库存流水保留周期与归档｜待确认”；DEC-INV-DECISIONS 1.2 BLOCK-INV-005 |
| 修订记录 | 阶段 C：[INVENTORY-DECISION-CLOSURE-002](INVENTORY-DECISION-CLOSURE-002.md) §3 `CONFIRMED`（首期不归档、可扩展预留）；本轮同步 INVENTORY-001 §14 状态行 |
| 影响引用 | INVENTORY-001、DEC-INV-DECISIONS §3、INVENTORY-DB-001 §2／§3 |
| 关闭条件 | 正式结论形成 + 归档策略进入 INVENTORY-DB-001 设计输入 |
| 验收证据 | 阶段 C 决策记录；INVENTORY-DB-001 §3 明确“不设计归档字段、归档表或归档任务” |
| 缺口 | 具体归档周期仍 `PROPOSED`；状态非 `CLOSED`；无验收签署 |
| **结论** | **未关闭（OPEN）** |

### BLOCK-INV-006　BUSINESS-ARCHITECTURE 旧公式

| 要素 | 内容 |
|---|---|
| 原文依据 | 第 6.1 节原字段 `on_hand_qty`（实物库存）、公式 `available = onHand - reserved - unavailable`；第 6.2 节“确认扣减 2 → 实物 -2”；第 6.3 节“支付成功后确认销售库存扣减” |
| 修订记录 | 阶段 D：[INVENTORY-DOC-SYNC-001](INVENTORY-DOC-SYNC-001.md) §2.1 改写 §6.1／6.2／6.3 并新增修订记录段；本轮同步决策表 DEC-BIZ-005 状态 |
| 影响引用 | BUSINESS-ARCHITECTURE、DEC-INV-DECISIONS §1.2、INVENTORY-DB-001 CONF-DB-001 |
| 关闭条件 | §6.1／6.2／6.3 改写 + 评审确认 + 引用同步 |
| 验收证据 | 字段改为 `total/reserved/allocated/locked/sold/available`，公式 `available = total - reserved - allocated - locked`；操作表含五类动作并注明“禁止双扣”；修订前后原文留存 |
| 缺口 | **评审确认缺失**；`verify_docs.py PASS` 仅证明结构，不构成业务正确性证据 |
| **结论** | **未关闭（OPEN）** |

### BLOCK-INV-007　ORDER-001 旧公式

| 要素 | 内容 |
|---|---|
| 原文依据 | 第 14 章“可售库存 = 实物库存 - 已预占库存 - 不可售库存”；第 846 行“支付成功后的销售库存扣减，不等于仓库实际出库”（正确表述，保留） |
| 修订记录 | 阶段 D：[INVENTORY-DOC-SYNC-001](INVENTORY-DOC-SYNC-001.md) §2.2 公式改写并新增修订记录段；本轮补齐与 DEC-INV-107／108、PREM-001 的显式交叉引用，并同步 DEC-ORDER-006 状态 |
| 影响引用 | ORDER-001、DEC-INV-DECISIONS §1.2、INVENTORY-DB-001 |
| 关闭条件 | 公式改写 + 交叉引用建立 + 评审确认 |
| 验收证据 | 公式改为 `available = total - reserved - allocated - locked`；修订记录留存；交叉引用已补齐 |
| 缺口 | **评审确认缺失**；订单中心整体仍未冻结 |
| **结论** | **未关闭（OPEN）** |

### BLOCK-INV-008　PROJECT-OVERVIEW 旧公式

| 要素 | 内容 |
|---|---|
| 原文依据 | 库存模型原表述“可售库存 = 实际库存 - 锁定库存 - 不可售库存”，且“实际库存＝仓库实际持有数量”“锁定库存＝已被订单预占”混淆销售账本与物理库存 |
| 修订记录 | 阶段 D：[INVENTORY-DOC-SYNC-001](INVENTORY-DOC-SYNC-001.md) §2.3 重定义销售账本字段并新增修订记录段 |
| 影响引用 | PROJECT-OVERVIEW、README、INVENTORY-DB-001 |
| 关闭条件 | 修订并核对 |
| 验收证据 | 本轮核对：全文检索旧公式仅存于修订记录／冲突登记／治理表历史列，正文无第三种旧公式；公式统一为 `available = total - reserved - allocated - locked` |
| 缺口 | 阶段 E 核对证据由本文提供；**无独立评审／验收签署** |
| **结论** | **未关闭（OPEN）** |

### 3.9 验收汇总

| 阻塞 | 原文依据 | 修订记录 | 影响引用 | 关闭条件 | 验收证据 | 结论 |
|---|---|---|---|---|---|---|
| BLOCK-INV-001 | 有 | 有 | 有 | 未满足（缺评审通过） | 部分 | OPEN |
| BLOCK-INV-002 | 有 | 有 | 有 | 未满足（非 CLOSED） | 部分 | OPEN |
| BLOCK-INV-003 | 有 | 有 | 有 | 未满足（非 CLOSED） | 部分 | OPEN |
| BLOCK-INV-004 | 有 | 有 | 有 | 未满足（DB-04 初稿待复核、DDL 未验证） | 部分 | OPEN |
| BLOCK-INV-005 | 有 | 有 | 有 | 未满足（非 CLOSED） | 部分 | OPEN |
| BLOCK-INV-006 | 有 | 有 | 有 | 未满足（缺评审确认） | 部分 | OPEN |
| BLOCK-INV-007 | 有 | 有 | 有 | 未满足（缺评审确认） | 部分 | OPEN |
| BLOCK-INV-008 | 有 | 有 | 有 | 未满足（缺独立验收签署） | 部分 | OPEN |

**合计：0 项 CLOSED，8 项 OPEN。**

## 4. DB-03 三项评审登记（待定论）

按执行顺序，DB-03 专项评审须在阶段 E 通过后进行；本文仅登记评审要点与建议输入，**不代替评审作出定论**。

| 评审编号 | 事项 | 必须明确的结论 | 评审要点／建议输入 | 当前 |
|---|---|---|---|---|
| DB03-R-001（相关） | `uk_trade_no` | 一笔交易是否唯一对应一张预占单；明确唯一约束作用域及重试规则 | 首期全量预占（DEC-INV-105／110）与“一笔交易一张预占单”一致；建议明确作用域为 `(tenant_id, trade_no)` 还是全局 `trade_no`；重试规则须区分“同幂等键同摘要→返回原单”“同幂等键不同 `request_hash`→拒绝”“同交易不同预占请求→按裁决处理”；未来分批预占须新开决策并重定义批次模型 | 待专项评审 |
| DB03-R-008 | 异常状态承载方式 | 明确独立状态／异常记录表／补偿任务三者取舍，及正常状态机与异常处理边界 | 当前 DB-03 四终态 + DB-10 异常单承载为**设计草案**；须评审确认是否保留 `EXCEPTION` 状态，或统一由异常单／补偿任务处理；边界须保证“终态不可直接改写” | 待专项评审 |
| DB03-R-005 | 支付／超时业务裁决 | 明确并发裁决依据、时间口径、补偿及退款路径 | **不得**采用“谁先拿到数据库锁谁成功”。须定义：支付成功时间可信来源（支付中心 `PaymentSucceeded` 事件时间＋`event_id`）、回调延迟与乱序处理、超时关闭结果、库存释放结果的优先关系；支付成功但库存已释放时必须走 DB-10 异常单与支付／交易补偿（含退款路径），库存中心不得改终态或恢复库存 | 待专项评审（依赖支付中心确认） |

## 5. 门禁结论与下一步

1. **门禁状态：已通过。** 八项阻塞已由项目负责人在 [STAGE-E-ACCEPTANCE-001](STAGE-E-ACCEPTANCE-001.md) 逐项签署关闭（8/8 `CLOSED`）；BLOCK-INV-004 的 DDL 未实测残余风险已由责任人明确接受并记录。
2. **暂停项解除**：DB-05 `inv_stock_ledger` 已解锁，可进入设计阶段。
3. **DB-03／DB-04**：三项评审未定论，DB-03 不回修；DB-04 初稿已整合于 [INVENTORY-DB-001](../../docs/05-数据库设计/INVENTORY-DB-001-库存中心数据库设计.md) 第 8 章，但专项复核须待 DB-03 三项评审定论后启动，当前不视为已复核。
4. **下一步（按顺序）**：
   1. 为八项阻塞补齐评审／验收签署与正式 `CLOSED` 记录，并逐项核对引用；
   2. 对 DB-04 初稿（INVENTORY-DB-001 第 8 章）启动专项复核并保存复核证据；
   3. 召开 DB-03 专项评审，定论 DB03-R-001／R-008／R-005 并回修设计；
   4. 复核 DB-04 与评审结论一致性；
   5. 重新执行阶段 E 复核，八项全部 `CLOSED` 后方可进入 DB-05。
5. **验证说明**：`verify_docs.py PASS` 仅证明文档结构与本地链接有效，本记录不将其作为业务决策正确或阻塞关闭的依据。
