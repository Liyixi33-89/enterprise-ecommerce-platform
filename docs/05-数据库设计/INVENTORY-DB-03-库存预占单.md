# DB-03 库存预占单 inv_reservation

> 本文由 [INVENTORY-DB-001 库存中心数据库设计](INVENTORY-DB-001-库存中心数据库设计.md) 按表拆分；内容为原第 7 章，保留原章节编号以便交叉引用。DDL 均为设计草案，**非可执行 Flyway 脚本**。

## 7. DB-03　库存预占单 `inv_reservation`

> **边界声明**：本节为设计草案，**非可执行 Flyway 脚本**。BLOCK-INV-001～008 已由阶段 E 验收关闭（8/8 `CLOSED`，见 [STAGE-E-ACCEPTANCE-001](../02-业务总体设计/STAGE-E-ACCEPTANCE-001.md)），但 DB-03 三项专项评审尚未形成定论，因此本轮继续保持草案状态，不代表评审已通过。本节吸收用户提交的 DB-03 草案，并按已确认口径（[DEC-INV-DECISIONS](../02-业务总体设计/DEC-INV-DECISIONS.md) 第 0.4／0.5 节、[AGENTS.md](../../AGENTS.md) 第 35 行）修正冲突项；未关闭事项见 7.11，不固化到字段、索引或约束。

### 7.1 设计目标与职责边界

`inv_reservation` 是库存预占主表，记录一次完整预占业务，解决：唯一预占单创建、交易／父订单／业务请求关联、重复请求幂等、有效期管理、支付／主动释放／超时释放的并发裁决、单一有效终态、以及为 DB-04 多仓明细提供主表。

| 表 | 职责 |
|---|---|
| DB-03 `inv_reservation` | 整笔预占的业务控制状态；**不保存权威库存数量** |
| DB-04 `inv_reservation_item` | 各 SKU、各仓库的实际预占数量与明细进度 |
| DB-02 `inv_stock_account` | 销售库存账户数量（`total/reserved/allocated/locked/sold`） |
| DB-05 `inv_stock_ledger` | 库存数量变化流水 |
| DB-08 `inv_stock_operation` | 幂等操作记录 |
| DB-10 | Outbox 事件、对账与异常单 |

DB-03 不负责支付渠道状态，也不以预占单状态代替 DB-04 的明细进度。

### 7.2 设计输入冲突登记 CONF-DB-002（DB-03 草案）

| # | 草案写法 | 本分册处理 | 依据 |
|---|---|---|---|
| 1 | `business_entity_id`（经营主体 ID） | 改为 `owner_entity_id` + `business_entity_type`（`PLATFORM_SELF`／`MERCHANT`）；与 DB-02 对齐 | DEC-INV-101 术语对齐；DB-02 §6.2 |
| 2 | ER 图 `INV_STOCK_ACCOUNT.on_hand_qty / reserved_qty` | 改为 `total_stock / reserved_stock / allocated_stock / locked_stock / sold_stock / available_stock` | CONF-DB-001；DEC-INV-103／104 |
| 3 | `CONFIRMED` 释义“支付确认，销售库存扣减完成” | 改为“支付确认，`reserved -q、allocated +q`，`total` 不变”；销售账本不在支付时减少 | DEC-INV-107／108；PREM-001 |
| 4 | 四状态、移除 `EXCEPTION` | 保留四状态；异常协调由 DB-10 异常单／补偿流水承载，不写入 `status`（与上一轮初稿的 `EXCEPTION` 状态差异在此登记，待评审 DB03-R-008） | DEC-INV-114；不隐式覆盖 |
| 5 | 字段名 `status` | 沿用本分册 `reservation_status`，保持 §6／§7 一致 | 本分册内部一致性 |
| 6 | `expires_at`／`reserved_at` | 沿用本分册 `expire_time`／`reserved_at` | 本分册内部一致性 |
| 7 | 未包含 `tenant_id` | 补 `tenant_id BIGINT NOT NULL DEFAULT 1`，服务端填充 | DEC-INV-102 |
| 8 | DB03-R-004“待正式关闭 DEC-BIZ-006” | 已由阶段 B `CONFIRMED`：首期默认 30 分钟为**可配置值、不硬编码**；仍非 `CLOSED`，阶段 E 已关闭 | BUSINESS-DECISION-CLOSURE-001 |
| 9 | DB03-R-006“待正式关闭原始 DEC-INV-003” | 已由阶段 C `CONFIRMED`：首期开放**受控**的一明细多仓（指定仓／商家指定仓／库存充足优先），不开放自动拆仓算法 | INVENTORY-DECISION-CLOSURE-002 |
| 10 | DB03-R-007“待正式关闭原始 DEC-INV-006” | 首期不归档已 `CONFIRMED`，具体归档周期仍 `PROPOSED`；本表不设计归档字段 | INVENTORY-DECISION-CLOSURE-002 |
| 11 | DB03-R-005“待支付中心确认” | DEC-INV-106 机制已冻结：释放前**先核实支付权威结果，未知则继续查单、不得释放**；业务裁决细节仍待确认 | DEC-INV-106 |
| 12 | `uk_trade_no` 作为唯一约束 | 采纳为“当前推荐方案，待确认”（首期一笔交易一次全量预占），登记 DB03-R-001，不视为已冻结 | DEC-INV-105／110 |

> CONF-DB-002 只修正术语、公式口径与过期状态描述，**不改变草案的工程机制**（CAS、行锁、事务边界、18 项验收用例均保留）。

### 7.3 业务关系与关联单据

```mermaid
erDiagram
    INV_RESERVATION ||--o{ INV_RESERVATION_ITEM : contains
    INV_STOCK_ACCOUNT ||--o{ INV_RESERVATION_ITEM : "reserved by"

    INV_RESERVATION {
        bigint id PK
        bigint tenant_id
        varchar reservation_no UK
        varchar idempotency_key UK
        varchar trade_no UK
        varchar parent_order_no
        bigint owner_entity_id
        varchar reservation_status
        datetime expire_time
    }
    INV_RESERVATION_ITEM {
        bigint id PK
        bigint reservation_id FK
        bigint stock_account_id FK
        bigint warehouse_id
        bigint sku_id
        bigint reserved_qty
    }
    INV_STOCK_ACCOUNT {
        bigint id PK
        bigint owner_entity_id
        bigint warehouse_id
        bigint sku_id
        bigint total_stock
        bigint reserved_stock
        bigint allocated_stock
        bigint locked_stock
        bigint sold_stock
        bigint available_stock
    }
```

- 一笔预占单可包含多个 SKU；一个 SKU 可拆分到多个仓库（首期受控开放，见 7.11 DB03-R-006）。
- 一笔预占单的所有明细**全量成功或全量失败**（DEC-INV-105）。
- `reservation_no` 为库存中心内部业务编号；`trade_no`／`parent_order_no` 为跨模块业务关联，**不设跨模块数据库外键**。

| 字段 | 说明 | 设计要求 |
|---|---|---|
| `trade_no` | 交易单号 | 必填，创建时即存在 |
| `parent_order_no` | 父订单号 | 订单创建后受控绑定，允许为空 |
| `owner_entity_id` | 库存所有权经营主体 | 必填（草案 `business_entity_id` 已按 DEC-INV-101 校正） |
| `reservation_no` | 预占单号 | 全局唯一 |
| `idempotency_key` | 幂等键 | 同一业务操作唯一，建议“业务类型 + 交易标识 + 操作类型”组合 |

`parent_order_no` 允许为空的原因：交易中心可能先预占、后创建订单。约束：创建时必须有 `trade_no`；订单创建成功后通过幂等绑定写入；**不允许把订单创建失败解释为预占成功且无需补偿**。

### 7.4 状态机与终态约束

```mermaid
stateDiagram-v2
    [*] --> RESERVED : 全量预占成功
    RESERVED --> CONFIRMED : 支付确认 reserved -q / allocated +q / total 不变
    RESERVED --> RELEASED : 主动释放 reserved -q / available +q
    RESERVED --> EXPIRED : 核实支付未成功后超时释放 reserved -q / available +q
    CONFIRMED --> [*]
    RELEASED --> [*]
    EXPIRED --> [*]
```

| 状态 | 含义（修正后） | 是否终态 |
|---|---|---|
| `RESERVED` | 预占成功，等待支付确认 | 否 |
| `CONFIRMED` | 支付确认完成：`reserved -q、allocated +q`，`total` 不变 | 是 |
| `RELEASED` | 主动释放成功：`reserved -q`，可售回补 | 是 |
| `EXPIRED` | 超时释放成功：资源**已实际释放**，非仅到达到期时间 | 是 |

**禁止迁移**：`CONFIRMED → RELEASED`、`CONFIRMED → EXPIRED`、`RELEASED → CONFIRMED`、`EXPIRED → CONFIRMED`、`RELEASED → EXPIRED`。已确认占用需取消时，不得走普通释放接口，须经“已支付未出库取消”凭证执行 `allocated -q`、`available +q`，或走售后／销售冲销（DEC-INV-107）。

若支付结果与超时释放冲突，不直接修改终态，进入 DB-10 异常单与支付／交易补偿对账；库存中心不得擅自把 `RELEASED` 改为 `CONFIRMED`。

超时判断以数据库时间为准：`expire_time <= CURRENT_TIMESTAMP(3)`，不依赖应用节点本地时钟。定时任务是发现手段，不是库存释放的权威执行者。

### 7.5 字段与 DDL 草案（非可执行脚本）

| 字段 | 类型 | 说明 |
|---|---|---|
| `tenant_id` | BIGINT | 租户，首期单值由服务端填充 |
| `owner_entity_id` / `business_entity_type` | BIGINT / VARCHAR(32) | 库存所有权主体与类型 |
| `reservation_no` / `idempotency_key` | VARCHAR(64) / VARCHAR(128) | 业务唯一号与幂等键 |
| `trade_no` / `parent_order_no` | VARCHAR(64) | 交易单号／父订单号（跨模块，无外键） |
| `reservation_status` | VARCHAR(32) | `RESERVED`／`CONFIRMED`／`RELEASED`／`EXPIRED` |
| `expire_time` / `reserved_at` | DATETIME(3) | 到期时间（配置值写入、不硬编码）／预占成功时间 |
| `confirmed_at` / `released_at` / `expired_at` | DATETIME(3) NULL | 三类终态完成时间 |
| `release_reason` | VARCHAR(64) NULL | 释放原因 |
| `request_hash` | CHAR(64) | 请求内容摘要，识别“相同幂等键、不同请求内容” |
| `version` | BIGINT UNSIGNED | 乐观锁版本，**不承担业务幂等** |
| `created_at` / `updated_at` | DATETIME(3) | 创建／更新时间 |

```sql
CREATE TABLE inv_reservation (
    id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键',
    tenant_id BIGINT NOT NULL DEFAULT 1 COMMENT '租户ID，服务端填充',
    reservation_no VARCHAR(64) NOT NULL COMMENT '库存预占单号（内部业务编号）',
    idempotency_key VARCHAR(128) NOT NULL COMMENT '幂等键：业务类型+交易标识+操作类型',
    trade_no VARCHAR(64) NOT NULL COMMENT '交易单号，跨模块关联不设外键',
    parent_order_no VARCHAR(64) DEFAULT NULL COMMENT '父订单号，订单创建后绑定',
    owner_entity_id BIGINT NOT NULL COMMENT '库存所有权经营主体',
    business_entity_type VARCHAR(32) NOT NULL COMMENT 'PLATFORM_SELF/MERCHANT',
    reservation_status VARCHAR(32) NOT NULL DEFAULT 'RESERVED'
        COMMENT 'RESERVED/CONFIRMED/RELEASED/EXPIRED',
    expire_time DATETIME(3) NOT NULL COMMENT '预占到期时间，配置值不硬编码',
    reserved_at DATETIME(3) NOT NULL COMMENT '预占成功时间',
    confirmed_at DATETIME(3) DEFAULT NULL COMMENT '支付确认完成时间',
    released_at DATETIME(3) DEFAULT NULL COMMENT '主动释放完成时间',
    expired_at DATETIME(3) DEFAULT NULL COMMENT '超时释放完成时间',
    release_reason VARCHAR(64) DEFAULT NULL COMMENT '释放原因',
    request_hash CHAR(64) NOT NULL COMMENT '预占请求内容摘要',
    version BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '乐观锁版本',
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3)
        ON UPDATE CURRENT_TIMESTAMP(3),
    PRIMARY KEY (id),
    UNIQUE KEY uk_reservation_no (reservation_no),
    UNIQUE KEY uk_idempotency_key (idempotency_key),
    UNIQUE KEY uk_trade_no (trade_no),               /* 待确认 DB03-R-001 */
    KEY idx_status_expire (reservation_status, expire_time),
    KEY idx_parent_order_no (parent_order_no),
    KEY idx_owner_created (owner_entity_id, created_at),
    CONSTRAINT chk_reservation_status CHECK (
        reservation_status IN ('RESERVED','CONFIRMED','RELEASED','EXPIRED')
    ),
    CONSTRAINT chk_reservation_terminal_time CHECK (
        (reservation_status = 'RESERVED'
            AND confirmed_at IS NULL AND released_at IS NULL AND expired_at IS NULL)
        OR (reservation_status = 'CONFIRMED'
            AND confirmed_at IS NOT NULL AND released_at IS NULL AND expired_at IS NULL)
        OR (reservation_status = 'RELEASED'
            AND confirmed_at IS NULL AND released_at IS NOT NULL AND expired_at IS NULL)
        OR (reservation_status = 'EXPIRED'
            AND confirmed_at IS NULL AND released_at IS NULL AND expired_at IS NOT NULL)
    )
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci
  COMMENT='库存预占单主表（设计草案，非可执行）';
```

> 三个唯一约束审查：`uk_reservation_no` 必须保留；`uk_idempotency_key` 要求幂等键生成范围全局唯一；`uk_trade_no` 为**当前推荐方案、待确认**——若未来支持分批／重新预占，须重定义唯一键与批次模型，不得无意锁死扩展能力。`request_hash` 用于识别“相同幂等键、不同请求内容”，命中时拒绝并返回幂等冲突。

### 7.6 核心状态迁移 SQL

支付确认、主动释放、超时释放均只在 `RESERVED` 上做条件迁移：

```sql
-- 支付确认（支付权威事实须在进入本地事务前取得，不在事务内调用外部 API）
UPDATE inv_reservation
   SET reservation_status = 'CONFIRMED',
       confirmed_at = CURRENT_TIMESTAMP(3),
       updated_at = CURRENT_TIMESTAMP(3)
 WHERE reservation_no = ?
   AND reservation_status = 'RESERVED';
-- 注：确认动作为 reserved -q、allocated +q，total 不变；不检查 expire_time

-- 主动释放
UPDATE inv_reservation
   SET reservation_status = 'RELEASED',
       released_at = CURRENT_TIMESTAMP(3),
       release_reason = ?,
       updated_at = CURRENT_TIMESTAMP(3)
 WHERE reservation_no = ?
   AND reservation_status = 'RESERVED';

-- 超时释放（仅作为状态迁移条件的一部分，不可单独执行）
UPDATE inv_reservation
   SET reservation_status = 'EXPIRED',
       expired_at = CURRENT_TIMESTAMP(3),
       release_reason = 'PAYMENT_TIMEOUT',
       updated_at = CURRENT_TIMESTAMP(3)
 WHERE reservation_no = ?
   AND reservation_status = 'RESERVED'
   AND expire_time <= CURRENT_TIMESTAMP(3);
```

并发仲裁流程（支付确认 vs 超时释放）：

1. 开启数据库事务（**支付结果核实已在事务外完成**）。
2. `SELECT ... FOR UPDATE` 按 `reservation_no` 锁定预占单。
3. 判断当前状态；已是终态则返回幂等结果或业务冲突。
4. 为 `RESERVED` 时，按已取得的支付权威结果与 `expire_time` 决定分支。
5. 按账户唯一键固定顺序更新 DB-02 所有账户。
6. 写入 DB-05 流水与 DB-08 操作记录。
7. 更新 DB-03 状态与终态时间。
8. 提交事务；任一步失败整批回滚，状态保持 `RESERVED` 待补偿。

行锁 + 状态条件保证单一终态。注意：**“谁先拿到数据库锁”不等于“谁有支付业务优先权”**；支付成功时间、交易关闭规则须与支付中心共同裁决（DB03-R-005）。

### 7.7 父订单绑定

```sql
UPDATE inv_reservation
   SET parent_order_no = ?,
       updated_at = CURRENT_TIMESTAMP(3)
 WHERE reservation_no = ?
   AND parent_order_no IS NULL
   AND reservation_status = 'RESERVED';
```

| 结果 | 处理 |
|---|---|
| 更新成功 | 绑定完成 |
| 已绑定相同订单号 | 幂等成功 |
| 已绑定不同订单号 | 拒绝并记录异常 |

订单创建失败时，由交易编排层触发库存释放，不允许预占长期占用库存。

### 7.8 事务边界与数据一致性

**创建预占**：幂等记录 → 创建 DB-03 → 按固定顺序更新 DB-02 全部账户 → 写 DB-04 明细 → DB-05 流水 → DB-08 操作记录 → DB-10 Outbox，任一失败全回滚。

**支付确认**：锁定 DB-03 → 校验 `RESERVED` 与支付权威事实 → 更新 DB-02（`reserved -q、allocated +q`）→ 更新 DB-04 明细 → DB-05 流水 → DB-08 记录 → DB-03 置 `CONFIRMED` → Outbox。

**超时释放**：锁定 DB-03 → 校验 `RESERVED` 与 `expire_time` → 读 DB-04 全部明细 → 按账户唯一键排序 → 释放 DB-02（`reserved -q`）→ DB-05 流水 → 更新 DB-04 → DB-03 置 `EXPIRED` → DB-08／Outbox。

禁止出现：预占单 `EXPIRED` 但库存仍占用；`CONFIRMED` 但库存未转 `allocated`；`RELEASED` 但库存未释放；库存已释放但预占单仍 `RESERVED`。事务内禁止调用支付、订单或外部 WMS API。

### 7.9 异常场景

| 异常场景 | 正确处理 |
|---|---|
| 重复提交同一交易 | 返回原预占结果 |
| 相同幂等键、不同请求内容 | 拒绝，返回幂等冲突（`request_hash`） |
| 创建预占过程中库存不足 | 全事务回滚 |
| 预占成功但订单创建失败 | 触发补偿释放 |
| 支付事件重复 | 不重复确认扣减 |
| 支付事件与超时释放并发 | 锁定预占单，执行单一终态迁移 |
| 超时任务重复执行 | 终态幂等返回 |
| 释放库存过程中数据库异常 | 全事务回滚，状态保留 `RESERVED` 待补偿 |
| Outbox 发布失败 | 保留待发布事件，后台重试 |
| 支付成功但预占已释放 | 进入 DB-10 异常单与支付／交易补偿对账，**不得直接恢复库存或改终态** |

### 7.10 验收用例（DB-03）

编号沿用用户草案 DB03-AT-001～018；上一轮初稿中未被覆盖的 4 项补入为 019～022。

| 编号 | 场景 | 预期 |
|---|---|---|
| DB03-AT-001 | 创建正常预占单 | 成功 |
| DB03-AT-002 | 重复提交相同幂等键 | 返回原结果 |
| DB03-AT-003 | 相同幂等键、不同请求摘要 | 拒绝 |
| DB03-AT-004 | 同一交易重复创建预占单 | 唯一约束阻止重复 |
| DB03-AT-005 | 创建预占单时库存不足 | 全事务回滚 |
| DB03-AT-006 | 订单创建后绑定父订单 | 成功 |
| DB03-AT-007 | 重复绑定相同父订单 | 幂等成功 |
| DB03-AT-008 | 绑定不同父订单 | 拒绝 |
| DB03-AT-009 | 支付成功确认 | `CONFIRMED`，账户 `reserved -q、allocated +q`，`total` 不变 |
| DB03-AT-010 | 重复支付事件 | 不重复扣减 |
| DB03-AT-011 | 主动释放 | `RELEASED`，`reserved -q` |
| DB03-AT-012 | 到期后成功释放 | `EXPIRED` |
| DB03-AT-013 | 未到期触发超时释放 | 拒绝 |
| DB03-AT-014 | 支付确认和超时释放并发 | 只能有一个终态迁移成功 |
| DB03-AT-015 | 库存释放事务失败 | 全事务回滚 |
| DB03-AT-016 | Outbox 发布失败 | 事件可重试 |
| DB03-AT-017 | 已确认预占再次释放 | 拒绝 |
| DB03-AT-018 | 已释放预占再次确认 | 进入异常处理，不得修改终态 |
| DB03-AT-019 | 不同调用方使用相同幂等键 | 各自独立，不冲突（键须含调用方维度） |
| DB03-AT-020 | 超时任务到期但支付成功 | 不释放，状态保持 `CONFIRMED` |
| DB03-AT-021 | 多仓预占部分失败 | 整批回滚，无残留预占单 |
| DB03-AT-022 | `expire_time` 由配置写入 | 表结构无 30 分钟常量 |

### 7.11 待确认事项 DB03-R-001～011

| 编号 | 问题 | 当前建议／状态 | 状态来源 |
|---|---|---|---|
| DB03-R-001 | 一笔交易是否只允许一张预占单 | 首期一笔交易一张（`uk_trade_no`）；未来分批预占须重定义批次模型 | 待确认 |
| DB03-R-002 | 预占单是否必须关联交易单 | 必须 | 设计约束 |
| DB03-R-003 | 父订单号允许后补 | 允许，受控幂等绑定 | 设计建议 |
| DB03-R-004 | 预占有效期 | 统一配置，首期默认 30 分钟可配置、不硬编码；表仅存 `expire_time` | DEC-BIZ-006 已 `CONFIRMED`（非 CLOSED），阶段 E 已关闭 |
| DB03-R-005 | 支付成功与超时释放裁决规则 | 释放前先核实支付权威结果，未知查单不释放；业务裁决细节待支付中心确认 | DEC-INV-106 机制冻结；细节待确认 |
| DB03-R-006 | 单明细多仓 | DB-04 支持多行；首期开放受控拆仓（指定仓／商家指定仓／库存充足优先），不开放自动拆仓算法 | 原始 DEC-INV-003 已 `CONFIRMED`（非 CLOSED） |
| DB03-R-007 | 流水归档 | 本表不负责归档；首期不归档，具体周期待后续决策 | 原始 DEC-INV-006 首期不归档已 `CONFIRMED`，周期 `PROPOSED` |
| DB03-R-008 | 是否保留 `EXCEPTION` 状态 | 本设计移除，异常由 DB-10 异常单／补偿流水承载；与上一轮初稿差异已登记 | 待评审（CONF-DB-002 第 4 项） |
| DB03-R-009 | `status` 与 `reservation_status` 命名 | 本分册沿用 `reservation_status` | 设计建议 |
| DB03-R-010 | `expires_at` 与 `expire_time` 命名 | 本分册沿用 `expire_time` | 设计建议 |
| DB03-R-011 | 支付成功但预占已释放的补偿策略 | 走支付与交易异常对账，库存中心不改终态、不恢复库存 | 待支付中心确认 |

### 7.12 交付状态

已输出：完整建表 DDL 草案、四状态终态约束、交易／父订单关联模型、三类状态迁移 SQL、幂等与并发仲裁、本地事务边界、22 项验收用例、CONF-DB-002 冲突登记、11 项待确认事项。

未输出／未完成：数据库实际执行验证、正式评审；`uk_trade_no`、异常状态承载方式、支付／超时业务裁决仍为待确认，不得固化为正式结论。阶段 E 阻塞验收已关闭（8/8 `CLOSED`，见 [STAGE-E-ACCEPTANCE-001](../02-业务总体设计/STAGE-E-ACCEPTANCE-001.md)）；DB-04 `inv_reservation_item` 初稿见 DB-04 分册，其专项复核待 DB-03 评审结论；DB-05 已解锁。BLOCK-INV-004 的 DDL 未实测风险由责任人接受，须在实现阶段补测。
