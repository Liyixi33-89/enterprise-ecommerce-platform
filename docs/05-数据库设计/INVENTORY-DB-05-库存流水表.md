# DB-05 销售库存流水 inv_stock_ledger

> 本文由 [INVENTORY-DB-001 库存中心数据库设计](INVENTORY-DB-001-库存中心数据库设计.md) 按表拆分；内容为原第 9 章，保留原章节编号以便交叉引用。DDL 均为设计草案，**非可执行 Flyway 脚本**。

## 9. DB-05　销售库存流水 `inv_stock_ledger`

> **边界声明**：本节为设计草案，**非可执行 Flyway 脚本**。按 [STAGE-E-ACCEPTANCE-001](../02-业务总体设计/STAGE-E-ACCEPTANCE-001.md)，阶段 E 八项阻塞已 8/8 `CLOSED`、强制门禁已通过，**DB-05 已解锁**；但 DB-03 三项评审与 DB-04 专项复核尚未形成定论，其结果作为本表设计输入。启动本表设计**不等于**上述评审已通过，也不等于任何待决事项自动关闭。本节吸收用户提交的 DB-05 草案工程机制，并按已确认口径修正冲突项（CONF-DB-004）。

### 9.1 设计定位与账本边界

`inv_stock_ledger` 记录**销售库存账本**的变动历史，是追加写入的流水，不是当前余额表。

| 对象 | 职责 |
|---|---|
| DB-02 `inv_stock_account` | 保存当前销售库存余额（`total/reserved/allocated/locked/sold`） |
| DB-03 `inv_reservation` | 保存预占业务主单与控制状态 |
| DB-04 `inv_reservation_item` | 保存各订单明细的仓库分配数量 |
| DB-05 `inv_stock_ledger` | 保存销售库存账本变动流水 |
| DB-08 `inv_stock_operation` | 保存幂等操作记录 |
| 仓储／WMS 物理库存台账 | 保存实际入库、拣货、出库、盘点、退货验收等物理变化 |

**不负责**：创建或修改订单、判定支付结果、执行仓库拣货出库与物流发运、修改 DB-02 之外的库存余额、记录未经授权的余额修正、把支付确认占用解释成物理出库。

两本账通过业务单据与对账关系关联：销售账本的出库以本表 `OUTBOUND` 流水记录，WMS 的物理出库另记物理台账，二者凭履约出库凭证关联，**不允许互相冒充，也不允许在支付确认时再次扣减 `total_stock`**。

### 9.2 设计输入冲突登记 CONF-DB-004（DB-05 草案）

| # | 草案写法 | 本分册处理 | 依据 |
|---|---|---|---|
| 1 | “开始编制 DB-05 不代表阶段 E 的 BLOCK-INV-001～008 已验收关闭”“前置事项仍按原门禁记录” | **与仓库正式记录冲突，不采纳该表述**：阶段 E 已 8/8 `CLOSED`、门禁通过、DB-05 已解锁；改为“DB-03 三项评审与 DB-04 专项复核结果作为设计输入，启动设计不代表评审通过” | [STAGE-E-ACCEPTANCE-001](../02-业务总体设计/STAGE-E-ACCEPTANCE-001.md)；README |
| 2 | `available = total - reserved - allocated` | 改为 `available = total - reserved - allocated - locked`；新增 `locked_stock_before/delta/after` 三组字段 | [AGENTS.md](../../AGENTS.md) 第 35 行；DB-02 分册 §6.2；DEC-INV-103／104／115 |
| 3 | 变动矩阵无仓库出库、无冻结／解冻 | 补 `OUTBOUND`（`total -q、allocated -q、sold +q`）与 `LOCK_STOCK`／`UNLOCK_STOCK`（`locked ±q`），均按“建议类型、首期开放待评审”登记（DB05-R-010） | DB-02 分册 §6.3／6.4；DEC-INV-107／108／115 |
| 4 | 三组快照只覆盖 `total/reserved/allocated` | 补 `sold_stock_before/delta/after`，使快照覆盖全部会变化的 DB-02 数量字段 | DB-02 分册 §6.2 |
| 5 | 无 `tenant_id`、`stock_status`、`merchant_id` | 补三列并与 DB-02 账户维度对齐；`idx_owner_warehouse_sku_time` 增加 `stock_status`（是否冗余存储列见 DB05-R-011） | DEC-INV-102；DB-02 分册 §6.4；§9.11.1 |
| 6 | DB05-R-007“归档受原始 DEC-INV-006 及阶段 E 约束，待评审” | 改为：首期不归档已 `CONFIRMED`，具体周期仍 `PROPOSED`；**不设计归档字段、归档表或归档任务**，阶段 E 已关闭不改变该周期状态 | [INVENTORY-DECISION-CLOSURE-002](../02-业务总体设计/INVENTORY-DECISION-CLOSURE-002.md)；DEC-INV-113 |
| 7 | 用 `DECIMAL(21,0)` 转换规避无符号余额与有符号变动相加；可用库存 CHECK | 保留草案写法，但明确登记为**待实测风险**：须在目标 MySQL 8 小版本验证 CHECK 对 UNSIGNED/SIGNED 混算、下溢、溢出与严格模式的行为 | DDL 风险登记；DB05-R-013 |
| 8 | `uk_operation_line = (operation_no, operation_line_no)`；同操作不同账户允许不同流水行 | 保留唯一键；`operation_line_no` 必须按 `operation_no + stock_account_id` 稳定派生，重试不得生成新行；与 DB-08 幂等键统一后方可冻结 | DEC-INV-111；DB05-R-012 |
| 9 | “支付确认不产生物理出库流水” | 保留并强化：支付确认仅转占用；**销售账本侧出库**另记 `OUTBOUND`，通过履约凭证与 WMS 流水关联，不是同一本账 | PREM-001；DEC-INV-108 |
| 10 | 28 项验收用例 | 保留原 28 项，另补 DB05-AT-029～033 覆盖新增字段／类型、竞争裁决与双账本边界 | 本轮修订 |

> CONF-DB-004 只修正门禁表述、公式口径、遗漏字段／类型与风险登记；草案的流水粒度、三组快照、来源单据追溯、只追加与反向冲正、对账分类等工程机制均保留。**草案明示“不代表所有类型首期开放”，本分册延续该约束，不擅自宣布任何类型已获准上线。**

### 9.3 新库存模型与流水变动规则

与 DB-02 统一（不再采用 `on_hand_qty`／`reserved_qty` 旧模型）：

| 字段 | 业务含义 |
|---|---|
| `total_stock` | 销售库存账本中的总库存数量 |
| `reserved_stock` | 已预占、等待支付确认或释放的数量 |
| `allocated_stock` | 已支付确认占用的数量 |
| `locked_stock` | 冻结／质检隔离／残次不可售数量 |
| `sold_stock` | 累计出库统计，不参与可售公式 |
| 可用库存 | `available = total_stock - reserved_stock - allocated_stock - locked_stock` |

> `total_stock` 是**销售库存账本**字段，不得直接解释为仓库实时物理在库数量。

以数量 `q` 为例的变动矩阵（增量口径；`0` 表示不变）：

| 业务动作 | `total` | `reserved` | `allocated` | `locked` | `sold` | `ledger_type` |
|---|---|---|---|---|---|---|
| 初始入账／退货良品入可售 | `+q` | 0 | 0 | 0 | 0 | `INITIAL_INCREASE` |
| 预占成功 | 0 | `+q` | 0 | 0 | 0 | `RESERVATION` |
| 支付确认 | 0 | `-q` | `+q` | 0 | 0 | `PAYMENT_CONFIRM` |
| 主动释放 | 0 | `-q` | 0 | 0 | 0 | `RESERVATION_RELEASE` |
| 超时释放 | 0 | `-q` | 0 | 0 | 0 | `RESERVATION_EXPIRE` |
| 已支付订单取消释放销售占用 | 0 | 0 | `-q` | 0 | 0 | `ALLOCATED_RELEASE` |
| 仓库出库（销售账本侧） | `-q` | 0 | `-q` | 0 | `+q` | `OUTBOUND` |
| 冻结不可售 | 0 | 0 | 0 | `+q` | 0 | `LOCK_STOCK` |
| 解冻恢复可售 | 0 | 0 | 0 | `-q` | 0 | `UNLOCK_STOCK` |
| 销售库存调增 | `+q` | 0 | 0 | 0 | 0 | `STOCK_INCREASE` |
| 销售库存调减 | `-q` | 0 | 0 | 0 | 0 | `STOCK_DECREASE` |

关键边界：

1. 支付确认只是 `reserved → allocated`，**`total_stock` 不变，不产生物理出库流水**。
2. 仓库出库在销售账本侧记 `OUTBOUND` 并扣减 `total_stock` 一次；物理出库由 WMS 另记，两者靠业务单据关联（DB02-AT-007、DB05-AT-011／029）。
3. 已支付订单取消是否释放 `allocated_stock`，受订单取消、履约状态及售后规则约束；不能仅凭库存中心收到取消请求就执行。
4. 冻结不得侵占已预占／已支付确认数量（DB02-AT-013），`LOCK_STOCK` 写入前须校验 `total - reserved - allocated - locked >= q`。

### 9.4 流水粒度、字段与 DDL 草案

**粒度**：`一次库存操作 + 一个库存账户 = 一条库存流水`。一笔支付确认涉及两个 SKU、三个仓库账户，则写三条流水，不合并。每条流水独立回答：哪个账户变化、哪个操作触发、变更量、变更前后余额。

**字段分组**：

| 分组 | 字段 |
|---|---|
| 流水标识 | `id`、`ledger_no`、`operation_no`、`operation_line_no` |
| 账户维度 | `tenant_id`、`owner_entity_id`、`business_entity_type`、`merchant_id`、`warehouse_id`、`sku_id`、`stock_status`、`stock_account_id` |
| 业务类型 | `ledger_type` |
| 来源追溯 | `source_document_type`、`source_document_no`、`source_item_no`、`reservation_no`、`reservation_item_no` |
| 三组快照 | `total_stock_*`、`reserved_stock_*`、`allocated_stock_*`、`locked_stock_*`、`sold_stock_*`（`before`／`delta`／`after`）与 `available_stock_before`／`available_stock_after` |
| 关联与审计 | `related_ledger_no`、`remark`、`operator_type`、`operator_id` |
| 时间 | `occurred_at`、`created_at` |

余额字段用 `BIGINT UNSIGNED`，变动字段用有符号 `BIGINT`，禁止负数余额。不设 `deleted_at`：流水只追加，不提供逻辑删除或物理删除业务接口。

```sql
CREATE TABLE inv_stock_ledger (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键',

    ledger_no VARCHAR(64) NOT NULL COMMENT '库存流水业务编号',
    operation_no VARCHAR(64) NOT NULL COMMENT '库存操作业务编号',
    operation_line_no VARCHAR(64) NOT NULL COMMENT '操作明细行编号，按账户稳定派生',

    tenant_id BIGINT NOT NULL DEFAULT 1 COMMENT '租户ID，与DB-02账户一致',
    owner_entity_id BIGINT NOT NULL COMMENT '库存所有权经营主体，与DB-02一致',
    business_entity_type VARCHAR(32) NOT NULL COMMENT 'PLATFORM_SELF/MERCHANT',
    merchant_id BIGINT DEFAULT NULL COMMENT '商家ID，自营为空，与DB-02一致',
    warehouse_id BIGINT NOT NULL COMMENT '仓库ID，与DB-02一致',
    sku_id BIGINT NOT NULL COMMENT 'SKU ID，与DB-02一致',
    stock_status VARCHAR(32) NOT NULL DEFAULT 'GOOD' COMMENT '库存状态分区，与DB-02一致',
    stock_account_id BIGINT NOT NULL COMMENT 'DB-02库存账户ID，类型与DB-02主键一致',

    ledger_type VARCHAR(32) NOT NULL COMMENT '库存流水类型',

    source_document_type VARCHAR(32) NOT NULL COMMENT '来源单据类型',
    source_document_no VARCHAR(64) NOT NULL COMMENT '来源单据编号',
    source_item_no VARCHAR(64) DEFAULT NULL COMMENT '来源明细编号',
    reservation_no VARCHAR(64) DEFAULT NULL COMMENT '预占单编号',
    reservation_item_no VARCHAR(64) DEFAULT NULL COMMENT '预占明细编号',

    total_stock_before BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '变更前总库存',
    total_stock_delta BIGINT NOT NULL DEFAULT 0 COMMENT '总库存变动量',
    total_stock_after BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '变更后总库存',

    reserved_stock_before BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '变更前预占库存',
    reserved_stock_delta BIGINT NOT NULL DEFAULT 0 COMMENT '预占库存变动量',
    reserved_stock_after BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '变更后预占库存',

    allocated_stock_before BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '变更前已支付确认占用',
    allocated_stock_delta BIGINT NOT NULL DEFAULT 0 COMMENT '已支付确认占用变动量',
    allocated_stock_after BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '变更后已支付确认占用',

    locked_stock_before BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '变更前冻结库存',
    locked_stock_delta BIGINT NOT NULL DEFAULT 0 COMMENT '冻结库存变动量',
    locked_stock_after BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '变更后冻结库存',

    sold_stock_before BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '变更前累计出库',
    sold_stock_delta BIGINT NOT NULL DEFAULT 0 COMMENT '累计出库变动量',
    sold_stock_after BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '变更后累计出库',

    available_stock_before BIGINT UNSIGNED NOT NULL COMMENT '变更前可用库存快照',
    available_stock_after BIGINT UNSIGNED NOT NULL COMMENT '变更后可用库存快照',

    related_ledger_no VARCHAR(64) DEFAULT NULL COMMENT '关联或冲正流水编号',
    remark VARCHAR(512) DEFAULT NULL COMMENT '业务说明',
    operator_type VARCHAR(32) NOT NULL COMMENT '操作主体类型',
    operator_id BIGINT DEFAULT NULL COMMENT '操作主体ID，与项目ID类型一致',

    occurred_at DATETIME(3) NOT NULL COMMENT '业务发生时间',
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) COMMENT '流水落库时间',

    PRIMARY KEY (id),
    UNIQUE KEY uk_ledger_no (ledger_no),
    UNIQUE KEY uk_operation_line (operation_no, operation_line_no),

    KEY idx_stock_account_time (stock_account_id, created_at),
    KEY idx_owner_warehouse_sku_time
        (owner_entity_id, warehouse_id, sku_id, stock_status, created_at),
    KEY idx_source_document (source_document_type, source_document_no),
    KEY idx_reservation_no (reservation_no),
    KEY idx_reservation_item_no (reservation_item_no),
    KEY idx_ledger_type_time (ledger_type, created_at),
    KEY idx_related_ledger (related_ledger_no),

    CONSTRAINT chk_ledger_type CHECK (ledger_type IN (
        'INITIAL_INCREASE', 'RESERVATION', 'PAYMENT_CONFIRM',
        'RESERVATION_RELEASE', 'RESERVATION_EXPIRE', 'ALLOCATED_RELEASE',
        'OUTBOUND', 'LOCK_STOCK', 'UNLOCK_STOCK',
        'STOCK_INCREASE', 'STOCK_DECREASE'
    )),

    /* DB05-ISS-001：变更前后库存不变量，含 locked（与 DB-02 chk_occupied_le_total 同口径） */
    CONSTRAINT chk_stock_balance_before CHECK (
        CAST(reserved_stock_before AS DECIMAL(21,0))
        + CAST(allocated_stock_before AS DECIMAL(21,0))
        + CAST(locked_stock_before AS DECIMAL(21,0))
        <= CAST(total_stock_before AS DECIMAL(21,0))
    ),
    CONSTRAINT chk_stock_balance_after CHECK (
        CAST(reserved_stock_after AS DECIMAL(21,0))
        + CAST(allocated_stock_after AS DECIMAL(21,0))
        + CAST(locked_stock_after AS DECIMAL(21,0))
        <= CAST(total_stock_after AS DECIMAL(21,0))
    ),

    /* DB05-ISS-002：流水类型与变动方向绑定；未参与的字段 delta 必须为 0 */
    CONSTRAINT chk_ledger_type_delta CHECK (
        (ledger_type = 'INITIAL_INCREASE'
            AND CAST(total_stock_delta AS DECIMAL(21,0)) > 0
            AND CAST(reserved_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(allocated_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(locked_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(sold_stock_delta AS DECIMAL(21,0)) = 0)
        OR (ledger_type = 'RESERVATION'
            AND CAST(total_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(reserved_stock_delta AS DECIMAL(21,0)) > 0
            AND CAST(allocated_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(locked_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(sold_stock_delta AS DECIMAL(21,0)) = 0)
        OR (ledger_type = 'PAYMENT_CONFIRM'
            AND CAST(total_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(reserved_stock_delta AS DECIMAL(21,0)) < 0
            AND CAST(allocated_stock_delta AS DECIMAL(21,0)) > 0
            AND CAST(locked_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(sold_stock_delta AS DECIMAL(21,0)) = 0)
        OR (ledger_type IN ('RESERVATION_RELEASE', 'RESERVATION_EXPIRE')
            AND CAST(total_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(reserved_stock_delta AS DECIMAL(21,0)) < 0
            AND CAST(allocated_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(locked_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(sold_stock_delta AS DECIMAL(21,0)) = 0)
        OR (ledger_type = 'ALLOCATED_RELEASE'
            AND CAST(total_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(reserved_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(allocated_stock_delta AS DECIMAL(21,0)) < 0
            AND CAST(locked_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(sold_stock_delta AS DECIMAL(21,0)) = 0)
        OR (ledger_type = 'OUTBOUND'
            AND CAST(total_stock_delta AS DECIMAL(21,0)) < 0
            AND CAST(reserved_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(allocated_stock_delta AS DECIMAL(21,0)) < 0
            AND CAST(locked_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(sold_stock_delta AS DECIMAL(21,0)) > 0)
        OR (ledger_type = 'LOCK_STOCK'
            AND CAST(total_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(reserved_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(allocated_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(locked_stock_delta AS DECIMAL(21,0)) > 0
            AND CAST(sold_stock_delta AS DECIMAL(21,0)) = 0)
        OR (ledger_type = 'UNLOCK_STOCK'
            AND CAST(total_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(reserved_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(allocated_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(locked_stock_delta AS DECIMAL(21,0)) < 0
            AND CAST(sold_stock_delta AS DECIMAL(21,0)) = 0)
        OR (ledger_type = 'STOCK_INCREASE'
            AND CAST(total_stock_delta AS DECIMAL(21,0)) > 0
            AND CAST(reserved_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(allocated_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(locked_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(sold_stock_delta AS DECIMAL(21,0)) = 0)
        OR (ledger_type = 'STOCK_DECREASE'
            AND CAST(total_stock_delta AS DECIMAL(21,0)) < 0
            AND CAST(reserved_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(allocated_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(locked_stock_delta AS DECIMAL(21,0)) = 0
            AND CAST(sold_stock_delta AS DECIMAL(21,0)) = 0)
    ),
    CONSTRAINT chk_payment_confirm_pair CHECK (
        ledger_type <> 'PAYMENT_CONFIRM'
        OR CAST(allocated_stock_delta AS DECIMAL(21,0))
            = -CAST(reserved_stock_delta AS DECIMAL(21,0))
    ),
    CONSTRAINT chk_outbound_pair CHECK (
        ledger_type <> 'OUTBOUND'
        OR (CAST(allocated_stock_delta AS DECIMAL(21,0))
                = CAST(total_stock_delta AS DECIMAL(21,0))
            AND CAST(sold_stock_delta AS DECIMAL(21,0))
                = -CAST(total_stock_delta AS DECIMAL(21,0)))
    ),

    CONSTRAINT chk_total_stock_balance CHECK (
        CAST(total_stock_before AS DECIMAL(21,0))
        + CAST(total_stock_delta AS DECIMAL(21,0))
        = CAST(total_stock_after AS DECIMAL(21,0))
    ),
    CONSTRAINT chk_reserved_stock_balance CHECK (
        CAST(reserved_stock_before AS DECIMAL(21,0))
        + CAST(reserved_stock_delta AS DECIMAL(21,0))
        = CAST(reserved_stock_after AS DECIMAL(21,0))
    ),
    CONSTRAINT chk_allocated_stock_balance CHECK (
        CAST(allocated_stock_before AS DECIMAL(21,0))
        + CAST(allocated_stock_delta AS DECIMAL(21,0))
        = CAST(allocated_stock_after AS DECIMAL(21,0))
    ),
    CONSTRAINT chk_locked_stock_balance CHECK (
        CAST(locked_stock_before AS DECIMAL(21,0))
        + CAST(locked_stock_delta AS DECIMAL(21,0))
        = CAST(locked_stock_after AS DECIMAL(21,0))
    ),
    CONSTRAINT chk_sold_stock_balance CHECK (
        CAST(sold_stock_before AS DECIMAL(21,0))
        + CAST(sold_stock_delta AS DECIMAL(21,0))
        = CAST(sold_stock_after AS DECIMAL(21,0))
    ),
    CONSTRAINT chk_available_stock_before CHECK (
        CAST(total_stock_before AS DECIMAL(21,0))
        - CAST(reserved_stock_before AS DECIMAL(21,0))
        - CAST(allocated_stock_before AS DECIMAL(21,0))
        - CAST(locked_stock_before AS DECIMAL(21,0))
        = CAST(available_stock_before AS DECIMAL(21,0))
    ),
    CONSTRAINT chk_available_stock_after CHECK (
        CAST(total_stock_after AS DECIMAL(21,0))
        - CAST(reserved_stock_after AS DECIMAL(21,0))
        - CAST(allocated_stock_after AS DECIMAL(21,0))
        - CAST(locked_stock_after AS DECIMAL(21,0))
        = CAST(available_stock_after AS DECIMAL(21,0))
    )
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci
  COMMENT='销售库存变动流水表（设计草案，非可执行）';
```

**DDL 特别风险（未实测，不得视为已验证）**：

- `DECIMAL(21,0)` 转换用于规避无符号余额与有符号变动直接相加的类型问题，但必须在目标 MySQL 8 小版本实测 CHECK 对 UNSIGNED/SIGNED 混算、负数结果、下溢、溢出与严格模式的处理。
- 新增的 `chk_stock_balance_before/after`、`chk_ledger_type_delta`、`chk_payment_confirm_pair`、`chk_outbound_pair` 同样**未执行验证**；尤其须验证 MySQL 8.0.16+ 对长表达式 CHECK、字符串枚举分支与 `DECIMAL` 比较的实际行为（见 §9.12.5）。
- 数据库 CHECK 不能替代应用层校验：写入前须校验 `before + delta >= 0` 且不超过数量上限，并检查 `affectedRows`；约束失败按异常处理，不允许静默修正余额。
- `uk_operation_line` 唯一性依赖 `operation_line_no` 稳定且可重试（DB05-R-012）；须与 DB-08 幂等键设计统一（DB05-R-019）。
- 九个索引为初稿，未经执行计划与数据分布评估不得认定为最终方案（见 §9.8）。

### 9.5 核心流水写入规则

**预占成功**（示例账户 `total=100、reserved=10、allocated=20、locked=0`，预占 5 件）：`reserved 10→15`、`available` 由 70 变 65，`total` 不变；DB-02 更新成功后同事务追加一条 `RESERVATION` 流水。

**支付确认**（同上 5 件）：`reserved 15→10`、`allocated 20→25`、`available` 保持 65、`total` 保持 100，追加 `PAYMENT_CONFIRM`。该流水必须关联 `reservation_no`、`reservation_item_no`、支付确认来源单据与 `operation_no`。**不减 `total_stock`，不产生物理出库流水。**

**主动／超时释放**（5 件）：`reserved 15→10`、`available 65→70`，按触发原因分别写 `RESERVATION_RELEASE`／`RESERVATION_EXPIRE`。两种类型库存数量变化相同但审计含义不同，禁止合并成无法区分原因的类型。

**仓库出库**（5 件，销售账本侧）：`allocated 25→20`、`total 100→95`、`sold +5`、`available` 不变，追加 `OUTBOUND`；通过履约出库凭证与 WMS 物理流水关联，同一笔出库不得在销售账本重复扣减。

**冻结／解冻**（5 件）：冻结时 `locked 0→5`、`available` 减 5、`total` 不变，追加 `LOCK_STOCK`；解冻反向追加 `UNLOCK_STOCK`。不得冻结已预占或已支付确认的数量。

### 9.6 事务、幂等与禁止修改

DB-05 不独立开启库存变动事务，而是参与 DB-02 账户变更的**同一本地事务**：①校验幂等记录 → ②锁定 DB-02 账户 → ③检查状态与业务前置条件 → ④计算三组快照 → ⑤更新 DB-02 → ⑥插入 DB-05 → ⑦更新 DB-03／DB-04 状态（适用时）→ ⑧写 DB-08 → ⑨写 Outbox（适用时）→ ⑩提交。任一步失败全部回滚；事务内禁止调用支付、订单或外部 WMS API。

幂等层级：`operation_no → operation_line_no → stock_account_id`。要求：相同操作编号与操作行重复提交不得重复增减库存；相同幂等键不同请求内容必须拒绝并记异常；相同操作编号不同库存账户允许不同流水行；流水编号全局唯一；DB-08 与 DB-05 可双向追溯。`operation_line_no` 须由 `operation_no + stock_account_id` 稳定派生，重试不生成新行（DB05-R-012）。

只追加模式：不提供更新／删除流水接口，不允许后台页面或普通业务 SQL 修正历史流水。发现历史错误时，创建关联原流水的**反向流水**与正确的调整流水，原记录保留（DEC-INV-114）。

### 9.7 对账与异常处理

| 对账项目 | 核对内容 |
|---|---|
| DB-02 ↔ DB-05 | 账户当前余额是否等于期初余额加全部有效流水变动 |
| DB-03 ↔ DB-04 ↔ DB-05 | 预占主单、明细、预占／确认／释放流水数量是否一致 |
| 支付中心 ↔ DB-05 | 支付确认事件是否有对应确认流水，是否重复 |
| 释放任务 ↔ DB-05 | 每笔成功释放是否有对应释放流水 |
| DB-08 ↔ DB-05 | 幂等操作记录与流水是否一一对应 |
| 销售账本 ↔ 物理账本 | 按入库、出库、退货业务单据核对差异 |

异常分类至少包含：`MISSING_LEDGER`、`DUPLICATE_LEDGER`、`BALANCE_MISMATCH`、`RESERVATION_MISMATCH`、`PAYMENT_CONFIRM_MISMATCH`、`RELEASE_MISMATCH`、`PHYSICAL_SALES_STOCK_DIFF`。异常处理必须创建异常记录与补偿业务单，**禁止直接覆盖历史流水**；修复以反向流水完成。

### 9.8 索引与性能

| 索引 | 使用场景 |
|---|---|
| `uk_ledger_no` | 流水编号唯一 |
| `uk_operation_line` | 防止同一操作行重复落库（幂等） |
| `idx_stock_account_time` | 按库存账户查看历史 |
| `idx_owner_warehouse_sku_time` | 按主体、仓库、SKU、状态分区查询 |
| `idx_source_document` | 根据来源业务单据追踪 |
| `idx_reservation_no` | 根据预占主单查询 |
| `idx_reservation_item_no` | 根据预占明细查询 |
| `idx_ledger_type_time` | 按流水类型和时间统计 |
| `idx_related_ledger` | 查询反向或关联流水 |

共九个索引（两个唯一、七个普通）。流水为高写入量表，索引数量、分区与归档方案须结合数据量、查询模式与执行计划评估；首期不归档，**不因本表设计提前确定归档周期**（DB05-R-007）。

### 9.9 验收用例（DB-05）

保留草案 DB05-AT-001～028（初始化／预占／确认／释放／调增调减／`total` 不变／不重复扣减／幂等／唯一约束／CHECK／回滚／溢出／反向流水／权限拒绝／对账等），并补入：

| 编号 | 场景 | 预期 |
|---|---|---|
| DB05-AT-029 | 仓库出库 5 件 | `total -5`、`allocated -5`、`sold +5`，生成 `OUTBOUND` 流水 |
| DB05-AT-030 | 冻结／解冻 5 件 | `locked ±5`、`available` 随之变化、`total` 不变，生成 `LOCK_STOCK`／`UNLOCK_STOCK` |
| DB05-AT-031 | 含 `locked/sold` 的三组快照校验 | 余额与 `available` CHECK 全部通过；篡改任一快照被拒绝 |
| DB05-AT-032 | 支付确认与超时释放竞争 | 已确认的预占不得再释放；冲突记异常单走补偿，不直接改流水 |
| DB05-AT-033 | 销售出库与 WMS 物理流水 | 按履约凭证一一关联，销售账本只扣减一次 |
| DB05-AT-034 | `reserved + allocated + locked > total` 的流水 | `chk_stock_balance_before/after` 拒绝 |
| DB05-AT-035 | `PAYMENT_CONFIRM` 但 `total_stock_delta = -5` | `chk_ledger_type_delta` 拒绝 |
| DB05-AT-036 | `PAYMENT_CONFIRM` 但 `allocated_delta ≠ -reserved_delta` | `chk_payment_confirm_pair` 拒绝 |
| DB05-AT-037 | `OUTBOUND` 但 `sold_delta` 与 `total_delta` 不成反向配对 | `chk_outbound_pair` 拒绝 |
| DB05-AT-038 | 初始化入账与日常调增 | 均能通过类型 CHECK，由 `source_document_type` 与账户状态在应用层区分 |
| DB05-AT-039 | DB-08 记录成功但 DB-05 流水缺失 | 建异常单并补偿，不直接补写流水 |
| DB05-AT-040 | 同一原流水累计冲正量超过原变动量 | 服务层拒绝，对账任务可识别 |
| DB05-AT-041 | 业务应用账号执行 UPDATE／DELETE | 权限层拒绝 |

> DB05-AT-011“物理出库不重复扣减销售库存”与 DB05-AT-029 并不矛盾：前者约束支付确认阶段不得扣减，后者约束实际出库阶段销售账本侧必须且只扣减一次。

### 9.10 待评审事项 DB05-R-001～021

| 编号 | 事项 | 当前建议／状态 | 状态来源 |
|---|---|---|---|
| DB05-R-001 | 流水粒度 | 一次库存操作 + 一个库存账户一条流水 | 待评审 |
| DB05-R-002 | 业务类型编码 | 八类基础类型 + 本分册补入的 `OUTBOUND`／`LOCK_STOCK`／`UNLOCK_STOCK`，共 11 类；首期开放范围未批准 | 待评审 |
| DB05-R-003 | 余额快照 | 保存变更前、变动量、变更后，覆盖全部变化字段 | 待评审 |
| DB05-R-004 | 幂等唯一约束 | `operation_no + operation_line_no`，与 DB-08 统一 | 待评审 |
| DB05-R-005 | 物理库存流水 | 独立由仓储／WMS 管理，销售出库另记本表 | 待评审 |
| DB05-R-006 | 冲正机制 | 追加反向流水，不修改原记录 | 待评审 |
| DB05-R-007 | 历史流水归档 | 首期不归档已 `CONFIRMED`；具体周期仍 `PROPOSED`，阶段 E 已关闭不改变该状态 | INVENTORY-DECISION-CLOSURE-002 |
| DB05-R-008 | 分区策略 | 根据数据量和查询特征评估 | 待评审 |
| DB05-R-009 | 流水操作权限 | 应用账号仅允许 INSERT 和必要 SELECT | 待评审 |
| DB05-R-010 | 新增类型首期开放范围 | `OUTBOUND` 随出库链路必需；`LOCK_STOCK`／`UNLOCK_STOCK` 是否首期开放待评审 | 本轮新增 |
| DB05-R-011 | `tenant_id`／`stock_status` 冗余 | 本稿与 DB-02 对齐冗余存储；是否精简待评审 | 本轮新增 |
| DB05-R-012 | `operation_line_no` 派生规则 | 建议 `operation_no + stock_account_id` 稳定派生，须与 DB-08 幂等键统一 | 本轮新增 |
| DB05-R-013 | CHECK 实测 | `DECIMAL(21,0)` 转换、UNSIGNED/SIGNED 混算、下溢溢出须在目标 MySQL 8 小版本实测 | 本轮新增 |
| DB05-R-014 | `available_stock_*` 是否有符号 | DB-02 生成列为有符号 `BIGINT`；DB-05 用 `BIGINT UNSIGNED` + CHECK 失败即拒绝，差异为有意设计，是否完全同型待评审 | 本轮核对 |
| DB05-R-015 | 账户版本快照 | DB-05 不设 `version`；若需冗余，须用 `account_version BIGINT UNSIGNED NOT NULL DEFAULT 0` 与 DB-02 一致 | 本轮核对 |
| DB05-R-016 | 跨表 ID 类型统一 | DB-02／03 为 `BIGINT`，DB-04 草案为 `BIGINT UNSIGNED`；DB-05 已按 DB-02 对齐，DB-04 须统一评审 | 本轮核对 |
| DB05-R-017 | 同事务执行顺序统一 | DB-03 §7.6／§7.8 与 DB-04 §8.7 的明细更新顺序不一致；DB-05 按 §9.11.2 顺序落流水，正文回修待专项评审 | 本轮核对 |
| DB05-R-018 | 初始化与日常调增边界 | `INITIAL_INCREASE` 仅用于账户建账／期初入账，`STOCK_INCREASE` 用于存续期调增；由 `source_document_type` 与账户状态在应用层区分，数据库 CHECK 无法表达“首次” | 专项审查 ISS-003 |
| DB05-R-019 | DB-08 幂等契约 | `operation_no` 与 DB-08 操作编号一致；`operation_line_no` 由 `operation_no + stock_account_id` 稳定派生；`request_hash` 只在 DB-08 保存 | 专项审查 ISS-004，待评审 |
| DB05-R-020 | 流水权限矩阵 | 业务账号仅 SELECT/INSERT，对账账号只读，迁移账号按审批临时授权；DBA 高权限须配审计与变更审批 | 专项审查 ISS-005，待设计 |
| DB05-R-021 | 冲正累计与余额恢复 | 同一原流水可分多次冲正但累计不超原变动量；余额已被后续占用时不得无条件恢复，须先释放或走异常单 | 专项审查 ISS-006 |

### 9.11 三项后续核对结论

以下结论基于仓库现有 DB-02／DB-03／DB-04 设计；**只核对与登记，不修改其已登记状态，不宣布任何决策关闭**。

#### 9.11.1 DB-02 字段最终核对

| DB-02 字段 | DB-02 实际类型 | DB-05 对应字段 | 核对结论 |
|---|---|---|---|
| `total_stock` | `BIGINT UNSIGNED NOT NULL DEFAULT 0` | `total_stock_before/delta/after` | before/after 同类型并补 `DEFAULT 0`；delta 用有符号 `BIGINT NOT NULL DEFAULT 0` 表达增减 |
| `reserved_stock` | `BIGINT UNSIGNED NOT NULL DEFAULT 0` | `reserved_stock_before/delta/after` | 同上，已对齐 |
| `allocated_stock` | `BIGINT UNSIGNED NOT NULL DEFAULT 0` | `allocated_stock_before/delta/after` | 同上，已对齐 |
| `locked_stock`／`sold_stock` | `BIGINT UNSIGNED NOT NULL DEFAULT 0` | 对应三组快照 | 同口径，已对齐 |
| `available_stock` | `BIGINT`（STORED GENERATED，**有符号**防下溢） | `available_stock_before/after BIGINT UNSIGNED NOT NULL` | **有意差异**：流水是已校验快照，写库前由 CHECK 保证非负；若评审要求完全同型可改有符号，但 CHECK 必须保留（DB05-R-014） |
| `version` | `BIGINT UNSIGNED NOT NULL DEFAULT 0` | 无 | 流水只追加，乐观锁由 DB-02 `version` 承担，不冗余版本列；若评审要求账户版本快照，字段须为 `account_version BIGINT UNSIGNED NOT NULL DEFAULT 0`（DB05-R-015） |
| `owner_entity_id` | `BIGINT NOT NULL` | `owner_entity_id BIGINT NOT NULL` | 已由草案的 `BIGINT UNSIGNED` 修正为有符号 |
| `business_entity_type` | `VARCHAR(32) NOT NULL` | 同名同类型 | 一致 |
| `merchant_id` | `BIGINT NULL` | `merchant_id BIGINT DEFAULT NULL` | 已补，自营为空 |
| `tenant_id`／`warehouse_id`／`sku_id`／`stock_status` | `BIGINT`／`BIGINT`／`BIGINT`／`VARCHAR(32)` | 同名同类型 | 一致 |
| `id` | `BIGINT` | `stock_account_id BIGINT NOT NULL` | 引用键已由 `BIGINT UNSIGNED` 修正为与 DB-02 主键同型 |
| `account_status` | `VARCHAR(32) NOT NULL DEFAULT 'ACTIVE'` | 无 | DB-05 记录账户维度但不冗余状态；状态由 DB-02 权威校验 |

**跨表遗留问题**：DB-04 §8.5 的 `stock_account_id`／`owner_entity_id` 等仍为 `BIGINT UNSIGNED`，与 DB-02／DB-03 的 `BIGINT` 不一致。DB-05 已按账户表对齐，但该差异须由统一评审处理（DB05-R-016），不在 DB-05 单表内隐式消解。

#### 9.11.2 DB-03／DB-04 状态联动与同事务顺序

统一执行顺序（支付确认、主动释放、超时释放共用，全部在库存域本地事务内）：

| 步骤 | 动作 | 要点 |
|---|---|---|
| 1 | 事务外取得支付权威结果 | 禁止在库存事务内调用支付 API |
| 2 | 开启事务，前置幂等校验 | DB-08 幂等键 + DB-03 `request_hash` |
| 3 | `SELECT ... FOR UPDATE` 锁定 DB-03 主单 | `reservation_no` 为单一仲裁点 |
| 4 | 校验 `reservation_status = 'RESERVED'` | 终态则幂等返回或业务冲突 |
| 5 | 读取 DB-04 全部明细，按 `(owner_entity_id, warehouse_id, sku_id, stock_status)` 固定顺序处理 | 防死锁；与 DB-02 §6.7 的 `owner → warehouse → sku` 顺序兼容，`stock_status` 为同键内补充排序 |
| 6 | 条件更新 DB-02 各账户并检查 `affectedRows` | 数量口径见 §9.3 矩阵 |
| 7 | 更新 DB-04 明细状态与数量进度 | 同一主单明细同事务迁移 |
| 8 | 插入 DB-05 流水 | 同一 `operation_no`，按账户派生 `operation_line_no` |
| 9 | 写 DB-08 操作记录 | 与流水双向可追溯 |
| 10 | 更新 DB-03 终态与时间 | 单一终态 |
| 11 | 写 Outbox（适用时） | 失败整批回滚 |
| 12 | 提交 | 任一步失败全回滚，状态保留 `RESERVED` 待补偿 |

状态与流水类型映射：`PAYMENT_CONFIRM` ↔ DB-03 `CONFIRMED`＋DB-04 `confirmed_qty = reserved_qty`；`RESERVATION_RELEASE` ↔ `RELEASED`＋`released_qty = reserved_qty`；`RESERVATION_EXPIRE` ↔ `EXPIRED`＋`released_qty = reserved_qty`；`ALLOCATED_RELEASE`（已支付取消）须凭订单取消／履约／售后凭证，不属于普通 DB-03 状态迁移。

**发现的顺序不一致（登记，不擅自回修）**：DB-03 §7.6 并发流程在账户更新后直接写 DB-05，漏列 DB-04 明细更新；DB-03 §7.8 明确“账户 → DB-04 → DB-05”；DB-04 §8.7 则把明细状态更新放在账户更新之前。三者都在同一事务内，不影响原子性，但影响死锁顺序与审计可读性。DB-05 采用上表顺序，并登记为 DB05-R-017；DB-03／DB-04 正文回修须由各自专项评审决定。

**禁止出现**：主单 `CONFIRMED` 但明细仍 `RESERVED`；主单 `RELEASED`／`EXPIRED` 但账户未释放；账户已释放但主单仍 `RESERVED`；DB-05 流水与账户变更不在同一事务。

#### 9.11.3 支付成功与超时释放竞争

| 先取得 DB-03 行锁的分支 | 另一分支到达时 | 库存与流水 | 处理 |
|---|---|---|---|
| 支付确认 | 超时任务 | `reserved -q、allocated +q`，写 `PAYMENT_CONFIRM` | 超时任务见终态 `CONFIRMED`，幂等返回，不释放 |
| 超时释放 | 支付结果到达 | `reserved -q`，写 `RESERVATION_EXPIRE` | 不得改终态、不得恢复库存；进 DB-10 异常单与支付／交易补偿对账（DB03-R-005／011） |

- 释放前必须先核实支付权威结果；未知则继续查单、不得释放（DEC-INV-106）。
- 超时判断以数据库时间为准 `expire_time <= CURRENT_TIMESTAMP(3)`，不依赖应用节点本地时钟。
- “谁先拿到行锁”不等于“谁有支付业务优先权”；支付成功时间与交易关闭规则的裁决细节仍属 DB03-R-005，未定案前不得在 DB-05 侧自行判决。
- 支付确认阶段不产生 `total_stock` 变化；只有 `OUTBOUND` 流水才扣减 `total_stock`（DB05-AT-011／029）。

#### 9.11.4 流水归档决策边界

原始 DEC-INV-006 当前状态为：首期不归档 `CONFIRMED`，具体归档周期 `PROPOSED`；未发现正式评审将该周期改为 `CLOSED`。因此 DB-05 继续保持：**不设计归档字段、归档表、归档任务或分区周期**；DB05-R-007 维持待评审，不因阶段 E 关闭或本表出稿而提前视为已批准。

### 9.12 DB-05 V1.1 专项审查（第一轮）

> 审查结论：**P0 3 项、P1 4 项，初稿存在待修正项**。该轮仅修订 DB-05；DB-06 设计对象于其后确定，初稿见 DB-06 分册。阶段 E 八项验收与 DB-03／DB-04 专项评审独立保留，不因本轮继续设计而视为通过。

| 编号 | 问题 | 严重程度 | 处理要求 | 本轮处理 |
|---|---|---|---|---|
| DB05-ISS-001 | 缺少总库存、预占库存、已分配库存之间的余额约束 | P0 | 增加变更前后库存不变量 | DDL 已补 `chk_stock_balance_before/after`（含 `locked`），待实测 |
| DB05-ISS-002 | `ledger_type` 与三组库存变动量没有绑定 | P0 | 增加业务类型与变动方向校验 | DDL 已补 `chk_ledger_type_delta` 与两条配对约束，待实测 |
| DB05-ISS-003 | `INITIAL_INCREASE` 与 `STOCK_INCREASE` 业务边界重叠 | P1 | 明确初始化与日常调增的区别 | 已定义边界，登记 DB05-R-018 |
| DB05-ISS-004 | `uk_operation_line` 的幂等作用域尚未与 DB-08 对齐 | P0 | 明确操作编号、行编号、请求指纹关系 | 已给出契约草案，登记 DB05-R-019，**待 DB-08 评审** |
| DB05-ISS-005 | 流水不可修改、不可删除仅有文字约束 | P1 | 增加数据库权限与应用接口约束 | 已列权限矩阵，登记 DB05-R-020，**待安全／DBA 评审** |
| DB05-ISS-006 | 冲正流水缺少完整的原流水关联约束 | P1 | 明确冲正方向、数量和重复冲正规则 | 已补规则，登记 DB05-R-021 |
| DB05-ISS-007 | 流水归档策略仍依赖原始 DEC-INV-006 | P1 | 不得擅自确定归档周期 | 维持 §9.11.4 结论，周期仍 `PROPOSED` |

#### 9.12.1 P0 修订说明

**余额不变量**：审查建议的两条 CHECK 只覆盖 `reserved + allocated <= total`。按 DB-02 §6.3 `chk_occupied_le_total`，本分册扩展为 **`reserved + allocated + locked <= total`**，并同时约束 `before` 与 `after` 两侧。`reserved >= 0`、`allocated >= 0` 由 `BIGINT UNSIGNED` 列类型保证；`before + delta >= 0` 由无符号列与 CHECK 共同保证，应用层仍须前置校验。调减超过可用库存、冻结侵占已预占／已占用库存，都会被 after 侧不变量与条件更新 `affectedRows` 拒绝。

**类型与变动方向绑定**：`chk_ledger_type_delta` 对 11 类流水逐一固定方向，未参与字段的 delta 必须为 0；`chk_payment_confirm_pair` 要求 `allocated_delta = -reserved_delta`；`chk_outbound_pair` 要求 `allocated_delta = total_delta` 且 `sold_delta = -total_delta`。审查举例的 `PAYMENT_CONFIRM` 配 `total_stock_delta = -5` 会被 `chk_ledger_type_delta` 拒绝；**但余额 CHECK 单独并不能识别该类语义错误**——例如同时令 `reserved -5、allocated +5` 时，三组余额与可用库存约束仍可全部成立。这正是 DB05-ISS-002 必须独立绑定类型与方向的原因（DB05-AT-035）。

对审查矩阵的两点**显式扩展**（不是静默替换）：

1. 审查矩阵基于用户初稿的 8 类；本分册 CONF-DB-004 已补 `OUTBOUND`／`LOCK_STOCK`／`UNLOCK_STOCK`，方向矩阵同步扩展到 11 类，并补 `locked`／`sold` 两列。
2. “一条流水是否允许同时调整多个库存字段”：仅 `PAYMENT_CONFIRM`（`reserved`＋`allocated`）与 `OUTBOUND`（`total`＋`allocated`＋`sold`）允许，其余类型只动一个字段，由 CHECK 固化。

**确认**：每种类型的主变动量必须大于零（负数方向类型要求 `< 0`），不允许零变动流水；不允许调减超过可用库存；`STOCK_INCREASE/DECREASE` 只动 `total`，不得直接调整已预占或已支付确认占用；`ALLOCATED_RELEASE` 须凭订单取消／履约／售后凭证，不属于普通库存调整。

#### 9.12.2 P1 修订说明

**ISS-003 初始化与调增边界**（DB05-R-018）：`INITIAL_INCREASE` 仅用于账户建账／期初余额入账，生命周期内原则上一次；`STOCK_INCREASE` 用于账户存续期间的采购入库、退货良品入可售、调拨入等日常调增。两者数量方向相同，数据库 CHECK 无法表达“是否首次”，由应用服务校验 `source_document_type` 与 DB-02 账户状态区分；不得用 `INITIAL_INCREASE` 绕过日常调增的审批流程。

**ISS-004 DB-08 幂等契约**（DB05-R-019，待评审）：

1. `operation_no` 与 DB-08 操作编号**完全一致**，同一业务操作共用一个编号。
2. `operation_line_no` 由 `operation_no + stock_account_id` 稳定派生（具体格式待 DB-08 统一）；同一操作的同一账户重复提交必须复用相同行标识，不得生成新行。
3. 相同 `operation_no` + 相同请求内容 → 返回原流水，幂等成功，不新增、不重复增减。
4. 相同 `operation_no` + 不同请求内容 → 拒绝并记录异常；`request_hash` **只在 DB-08 保存**，DB-05 不重复保存一套可能不一致的幂等状态（本稿 DB-05 无 `request_hash` 列）。
5. DB-08 已成功但 DB-05 流水缺失 → 属于同事务不一致，**建 DB-10 异常单并走补偿，禁止直接补写流水**；修复以新流水／反向流水完成。

**ISS-005 权限矩阵**（DB05-R-020，待安全／DBA 评审）：

| 数据库账号 | 权限 |
|---|---|
| 库存业务应用账号 | `SELECT`、`INSERT` |
| 对账任务账号 | `SELECT` |
| 数据迁移账号 | 按审批临时授权 |
| 普通运营账号 | 不允许直接访问和修改流水 |

数据库管理员仍可能具备更高权限，因此还须审计日志与变更审批机制；应用侧不得提供 UPDATE／DELETE 接口或后台直接编辑入口（DB05-AT-024／025／041）。

**ISS-006 冲正规则**（DB05-R-021）：原流水永远保留；冲正流水必须填 `related_ledger_no` 指向**原流水**（不指向冲正流水，避免链式歧义）；冲正数量为原变动量的反向，累计冲正不得超过原变动量，同一原流水可分多次冲正；冲正使用新的 `operation_no` 与 `ledger_no`，生成新的 DB-05 记录；不允许修改原流水实现冲正。跨行累计量数据库 CHECK 无法表达，须由服务层校验、DB-08 幂等键与对账任务共同保证。余额恢复还须满足：若原库存数量已被后续预占／已支付确认占用，不得无条件调回，须先释放占用或走 DB-10 异常单与补偿业务单。

**ISS-007 归档**：维持 §9.11.4，不设计归档字段、归档表、归档任务或分区周期；不提前确定周期。

#### 9.12.3 审查状态

| 审查事项 | 状态 |
|---|---|
| 库存余额不变量 | 本轮已修订 DDL，**待 MySQL 实测** |
| 流水类型约束 | 本轮已修订 DDL，**待 MySQL 实测** |
| DB-08 幂等关系 | 待评审 |
| 冲正规则 | 本轮已补规则，累计量控制待评审 |
| 不可变权限 | 待安全／DBA 评审设计 |
| 归档策略 | 等待正式决策 |
| MySQL DDL 验证 | **未执行**（原因见 §9.12.5） |

#### 9.12.4 下一步执行顺序

1. 修订 DB-05 DDL，补齐余额与类型约束 —— **本轮已完成（未实测）**。
2. 与 DB-02／DB-03／DB-04 逐字段核对 —— **本轮已完成**（§9.11.1／§9.11.2）；DB-04 ID 类型遗留项 DB05-R-016 待统一评审。
3. 与 DB-08 统一幂等键和操作行编号 —— **待评审**（DB05-R-019）。
4. 完善冲正、权限、对账设计 —— 规则已补；权限矩阵待安全／DBA 评审，累计冲正待评审。
5. 更新 DB05-AT 验收用例并执行 DDL 验证 —— 用例已补至 **41 项**；DDL 验证**未执行**。
6. 形成 DB-05 V1.1 专项审查记录 —— 本节即记录；结论仍为「待修正项」，直至实测与评审证据齐全才可关闭。

#### 9.12.5 MySQL DDL 验证状态

- 环境事实：本机客户端为 `mysql Ver 8.0.45 for Win64 (MySQL Community Server - GPL)`；服务可连通（无密码连接返回 `ERROR 1045 Access denied`，不是连接失败）。
- **未使用任何口令，未做凭据猜测或探测**；当前无可用测试库账号。
- 因此 DDL **未在真实 MySQL 执行**：CHECK 实际执行行为、UNSIGNED/SIGNED 混算、长表达式 CHECK、下溢／溢出与严格模式均**未验证**，不得写「全绿」。
- 解除条件：取得仅能创建临时库的测试账号后，在临时表执行 DDL，并跑 DB05-AT-034～037 等负向用例，留存输出后再关闭审查项。

### 9.13 交付状态与下一步

已输出：字段与索引初稿、11 类流水变动矩阵、三组快照、事务与幂等规则、只追加冲正、对账与异常分类、41 项验收用例、CONF-DB-004 冲突登记、21 项待评审事项，§9.11 三项后续核对结论，以及 §9.12 DB-05 V1.1 第一轮专项审查记录（7 项问题与修订）。

未完成：MySQL DDL 执行验证（环境见 §9.12.5）、DB-05 专项审查关闭、DB-08 幂等契约评审、权限矩阵评审；DB-03 三项评审定论与 DB-04 专项复核结果尚未形成，须在首期开放范围冻结前补齐。

**下一步**：按 §9.12.4 顺序完成 P0/P1 修订验证与评审 → 关闭 DB-05 专项审查；DB-06 V1.0 初稿见 DB-06 分册、待专项审查且依赖 DB-05 闭合；DB-07～DB-10 仍受既定门禁约束，不因本表出稿而自动解锁。
