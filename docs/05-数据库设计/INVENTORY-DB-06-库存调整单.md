# DB-06 库存调整单 inv_stock_adjustment

> 本文由 [INVENTORY-DB-001 库存中心数据库设计](INVENTORY-DB-001-库存中心数据库设计.md) 按表拆分；正文为 V1.1 完整修订版（原第 11 章），历史 V1.0 主表初稿（原第 10 章）作为附录保留以供追溯。DDL 均为设计草案，**非可执行 Flyway 脚本**。

## 11. DB-06 V1.1　库存调整完整修订版

> **边界声明**：本节为专项审查后的完整修订草案，**非可执行 Flyway 脚本**。DB-06 V1.1 **暂不建议进入正式 DDL 验证**；P0 4 项／P1 6 项已在设计层面修订，但 DDL 实测、正式评审与 DB-05 V1.1 闭合均未完成。仍不进入 DB-07。

### 11.1 专项审查结果记录（V1.0 → V1.1）

| 编号 | 问题 | 等级 | V1.1 处理 |
|---|---|---|---|
| DB06-ISS-001 | 调整单主表与明细表关系未正式定义 | P0 | 新增 `inv_stock_adjustment_item`（§11.4），明确 1:N 与审计快照 |
| DB06-ISS-002 | 单一 `adjustment_type` 无法约束明细方向 | P0 | 整单单向：明细不得混调增/调减；明细冗余 `adjustment_type`，由**服务层**校验与主单一致（数据库无法跨表校验） |
| DB06-ISS-003 | 审批状态与执行状态混合 | P0 | 拆为 `approval_status`／`execution_status` 双维，移除单一 `status` |
| DB06-ISS-004 | 缺少执行幂等与执行记录模型 | P0 | 新增 `inv_stock_adjustment_execution`（§11.5），与 DB-08／DB-05 对齐 |
| DB06-ISS-005 | 审批人与提交人缺少互斥规则 | P1 | 审批服务强制校验，特殊授权单独审计（DB06-DEC-015） |
| DB06-ISS-006 | 审批历史无法由主表完整表达 | P1 | 归通用审批模块，主表只存 `approval_flow_no` 与最终摘要（DB06-DEC-014） |
| DB06-ISS-007 | `EXECUTING` 可能长期卡死 | P1 | 执行记录持久化 + 租约超时 + 幂等重试 + 最大次数后人工介入 |
| DB06-ISS-008 | 来源单据缺少重复生成约束 | P1 | DB-08 幂等键含来源单据类型/编号与业务场景（DB06-DEC-016） |
| DB06-ISS-009 | `item_count` 缺少一致性保障 | P1 | 提交时锁单重算实际明细数，CHECK 限制，提交后禁止增删明细 |
| DB06-ISS-010 | 提交后缺少不可变约束 | P1 | 版本 CAS；核心字段提交后不可改，成功后主表与明细均不可改 |

### 11.2 修订后的数据库对象清单

| 表名 | 职责 | 本轮状态 |
|---|---|---|
| `inv_stock_adjustment` | 调整单主表：主体、仓库、整单方向、审批与执行摘要 | V1.1 修订 |
| `inv_stock_adjustment_item` | 调整明细：SKU、账户、数量、执行时审计快照、流水关联 | 必须补充，本节已设计 |
| `inv_stock_adjustment_execution` | 执行批次、尝试次数、租约、结果与错误 | 必须补充，本节已设计 |
| `inv_stock_adjustment_approval` | 多级审批历史 | **不专门复制审批引擎**；归通用审批模块，归属待确认（DB06-DEC-014） |

### 11.3 双维状态与主表 DDL

**审批维度** `approval_status`：`NOT_SUBMITTED`（未提交）、`PENDING`（审批中）、`APPROVED`（审批通过）、`REJECTED`（审批拒绝）、`WITHDRAWN`（已撤回）。

**执行维度** `execution_status`：`NOT_STARTED`（尚未执行）、`PROCESSING`（执行中）、`SUCCEEDED`（执行成功）、`FAILED`（执行失败）、`CANCELLED`（已取消执行）。

组合语义：`APPROVED + NOT_STARTED` = 审批通过但库存未变；`APPROVED + SUCCEEDED` = 调整完成；`REJECTED + NOT_STARTED` 与 `WITHDRAWN + NOT_STARTED` = 未执行终态。审批通过**不等于**库存调整成功。主表不维护第三个可能不一致的 `status`。

```sql
CREATE TABLE inv_stock_adjustment (
    id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键，与DB-02主键同型',
    adjustment_no VARCHAR(64) NOT NULL COMMENT '调整单编号，全局唯一',
    tenant_id BIGINT NOT NULL DEFAULT 1 COMMENT '租户ID，服务端填充',

    owner_entity_id BIGINT NOT NULL COMMENT '库存归属经营主体',
    business_entity_type VARCHAR(32) NOT NULL COMMENT 'PLATFORM_SELF/MERCHANT',
    warehouse_id BIGINT NOT NULL COMMENT '所属仓库，整单唯一',

    adjustment_type VARCHAR(32) NOT NULL COMMENT '整单方向权威：INCREASE/DECREASE',
    reason_code VARCHAR(64) NOT NULL COMMENT '调整原因编码',
    reason_desc VARCHAR(500) DEFAULT NULL COMMENT '调整原因说明',
    source_doc_type VARCHAR(32) DEFAULT NULL COMMENT '来源单据类型',
    source_doc_no VARCHAR(64) DEFAULT NULL COMMENT '来源单据编号',

    approval_status VARCHAR(32) NOT NULL DEFAULT 'NOT_SUBMITTED'
        COMMENT 'NOT_SUBMITTED/PENDING/APPROVED/REJECTED/WITHDRAWN',
    execution_status VARCHAR(32) NOT NULL DEFAULT 'NOT_STARTED'
        COMMENT 'NOT_STARTED/PROCESSING/SUCCEEDED/FAILED/CANCELLED',
    item_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '明细行数，提交时锁定重算',
    approval_flow_no VARCHAR(64) DEFAULT NULL COMMENT '通用审批流程编号',

    submitted_by BIGINT DEFAULT NULL COMMENT '提交人',
    submitted_at DATETIME(3) DEFAULT NULL COMMENT '提交时间',
    approved_by BIGINT DEFAULT NULL COMMENT '最终审批人',
    approved_at DATETIME(3) DEFAULT NULL COMMENT '最终审批时间',
    rejected_by BIGINT DEFAULT NULL COMMENT '拒绝人',
    rejected_at DATETIME(3) DEFAULT NULL COMMENT '拒绝时间',
    reject_reason VARCHAR(500) DEFAULT NULL COMMENT '拒绝原因',
    executed_at DATETIME(3) DEFAULT NULL COMMENT '最近一次成功执行摘要',

    version BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '乐观锁版本，提交后变更核心字段须CAS',
    remark VARCHAR(500) DEFAULT NULL COMMENT '备注',
    created_by BIGINT NOT NULL COMMENT '创建人',
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_by BIGINT DEFAULT NULL COMMENT '更新人',
    updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3)
        ON UPDATE CURRENT_TIMESTAMP(3),

    PRIMARY KEY (id),
    UNIQUE KEY uk_adjustment_no (adjustment_no),
    KEY idx_owner_approval_created
        (owner_entity_id, business_entity_type, approval_status, created_at),
    KEY idx_warehouse_execution_created
        (warehouse_id, execution_status, created_at),
    KEY idx_source_doc (source_doc_type, source_doc_no),
    KEY idx_approval_flow_no (approval_flow_no),

    CONSTRAINT chk_adjustment_type CHECK (adjustment_type IN ('INCREASE','DECREASE')),
    CONSTRAINT chk_approval_status CHECK (approval_status IN (
        'NOT_SUBMITTED','PENDING','APPROVED','REJECTED','WITHDRAWN'
    )),
    CONSTRAINT chk_execution_status CHECK (execution_status IN (
        'NOT_STARTED','PROCESSING','SUCCEEDED','FAILED','CANCELLED'
    )),
    CONSTRAINT chk_adjustment_item_count CHECK (
        (approval_status IN ('NOT_SUBMITTED','WITHDRAWN') AND item_count >= 0)
        OR (approval_status IN ('PENDING','APPROVED','REJECTED') AND item_count > 0)
    ),
    CONSTRAINT chk_adjustment_approval_provenance CHECK (
        (approval_status = 'NOT_SUBMITTED'
            AND submitted_at IS NULL AND submitted_by IS NULL
            AND approved_at IS NULL AND approved_by IS NULL
            AND rejected_at IS NULL AND rejected_by IS NULL
            AND reject_reason IS NULL)
        OR (approval_status = 'PENDING'
            AND submitted_at IS NOT NULL AND submitted_by IS NOT NULL
            AND rejected_at IS NULL AND rejected_by IS NULL
            AND reject_reason IS NULL)
        OR (approval_status = 'APPROVED'
            AND submitted_at IS NOT NULL AND submitted_by IS NOT NULL
            AND rejected_at IS NULL AND rejected_by IS NULL
            AND reject_reason IS NULL)
        OR (approval_status = 'REJECTED'
            AND submitted_at IS NOT NULL AND submitted_by IS NOT NULL
            AND rejected_at IS NOT NULL AND rejected_by IS NOT NULL
            AND reject_reason IS NOT NULL)
        OR (approval_status = 'WITHDRAWN'
            AND ((submitted_at IS NULL AND submitted_by IS NULL)
                 OR (submitted_at IS NOT NULL AND submitted_by IS NOT NULL))
            AND approved_at IS NULL AND approved_by IS NULL
            AND rejected_at IS NULL AND rejected_by IS NULL
            AND reject_reason IS NULL)
    ),
    CONSTRAINT chk_adjustment_approval_execution CHECK (
        (approval_status = 'APPROVED'
            AND approved_at IS NOT NULL AND approved_by IS NOT NULL
            AND rejected_at IS NULL AND rejected_by IS NULL
            AND reject_reason IS NULL)
        OR (approval_status IN ('NOT_SUBMITTED','PENDING','REJECTED','WITHDRAWN')
            AND approved_at IS NULL AND approved_by IS NULL)
    ),
    CONSTRAINT chk_adjustment_execution_summary CHECK (
        (execution_status = 'SUCCEEDED'
            AND executed_at IS NOT NULL AND approval_status = 'APPROVED')
        OR (execution_status = 'PROCESSING'
            AND executed_at IS NULL AND approval_status = 'APPROVED')
        OR (execution_status IN ('FAILED','CANCELLED')
            AND executed_at IS NULL AND approval_status = 'APPROVED')
        OR (execution_status = 'NOT_STARTED' AND executed_at IS NULL)
    )
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci
  COMMENT='库存调整单主表V1.1（设计草案，非可执行）';
```

> `REJECTED → PENDING` 重提时须清除拒绝摘要，完整审批历史由通用审批模块保留。所有 CHECK 未实测（环境见 DB-05 分册 §9.12.5）。

### 11.4 调整明细表 DDL

一条明细对应一个 SKU 与一个库存账户；`adjustment_qty` 为正数，方向取自主单；before/after 为执行时审计快照，不是当前余额；`ledger_no` 关联 DB-05。明细冗余 `adjustment_type` 以便数据库校验数量方向，服务层须保证其与主单一致。

```sql
CREATE TABLE inv_stock_adjustment_item (
    id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键',
    adjustment_id BIGINT NOT NULL COMMENT '调整单ID',
    adjustment_no VARCHAR(64) NOT NULL COMMENT '调整单编号',
    adjustment_item_no VARCHAR(64) NOT NULL COMMENT '调整明细业务编号',
    tenant_id BIGINT NOT NULL DEFAULT 1 COMMENT '租户ID',
    owner_entity_id BIGINT NOT NULL COMMENT '库存归属经营主体',
    business_entity_type VARCHAR(32) NOT NULL COMMENT 'PLATFORM_SELF/MERCHANT',
    warehouse_id BIGINT NOT NULL COMMENT '仓库ID',
    stock_account_id BIGINT NOT NULL COMMENT 'DB-02库存账户ID',
    sku_id BIGINT NOT NULL COMMENT 'SKU ID',
    adjustment_type VARCHAR(32) NOT NULL COMMENT '方向，与主单一致',
    adjustment_qty BIGINT UNSIGNED NOT NULL COMMENT '调整数量，正数',

    before_total_stock BIGINT UNSIGNED NOT NULL COMMENT '执行前总库存快照',
    after_total_stock BIGINT UNSIGNED NOT NULL COMMENT '执行后总库存快照',
    before_reserved_stock BIGINT UNSIGNED NOT NULL COMMENT '执行前预占快照',
    after_reserved_stock BIGINT UNSIGNED NOT NULL COMMENT '执行后预占快照',
    before_allocated_stock BIGINT UNSIGNED NOT NULL COMMENT '执行前已支付占用快照',
    after_allocated_stock BIGINT UNSIGNED NOT NULL COMMENT '执行后已支付占用快照',
    before_locked_stock BIGINT UNSIGNED NOT NULL COMMENT '执行前冻结快照',
    after_locked_stock BIGINT UNSIGNED NOT NULL COMMENT '执行后冻结快照',
    before_sold_stock BIGINT UNSIGNED NOT NULL COMMENT '执行前累计出库快照',
    after_sold_stock BIGINT UNSIGNED NOT NULL COMMENT '执行后累计出库快照',
    before_available_stock BIGINT UNSIGNED NOT NULL COMMENT '执行前可用快照',
    after_available_stock BIGINT UNSIGNED NOT NULL COMMENT '执行后可用快照',

    ledger_no VARCHAR(64) DEFAULT NULL COMMENT '关联的DB-05流水编号',
    execution_status VARCHAR(32) NOT NULL DEFAULT 'NOT_STARTED'
        COMMENT 'NOT_STARTED/PROCESSING/SUCCEEDED/FAILED',
    error_code VARCHAR(64) DEFAULT NULL COMMENT '执行错误码',
    error_message VARCHAR(500) DEFAULT NULL COMMENT '执行错误说明',
    version BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '乐观锁版本',
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3)
        ON UPDATE CURRENT_TIMESTAMP(3),

    PRIMARY KEY (id),
    UNIQUE KEY uk_adjustment_item_no (adjustment_item_no),
    UNIQUE KEY uk_adjustment_account_sku (adjustment_id, stock_account_id, sku_id),
    KEY idx_adjustment_status (adjustment_id, execution_status),
    KEY idx_adjustment_no (adjustment_no),
    KEY idx_ledger_no (ledger_no),

    CONSTRAINT chk_item_type CHECK (adjustment_type IN ('INCREASE','DECREASE')),
    CONSTRAINT chk_item_qty CHECK (adjustment_qty > 0),
    CONSTRAINT chk_item_execution_status CHECK (
        execution_status IN ('NOT_STARTED','PROCESSING','SUCCEEDED','FAILED')
    ),
    /* 未执行/失败行的 before/after 允许相等；只有 SUCCEEDED 行才强制方向快照 */
    CONSTRAINT chk_item_total_delta CHECK (
        execution_status <> 'SUCCEEDED'
        OR (adjustment_type = 'INCREASE'
            AND CAST(before_total_stock AS DECIMAL(21,0))
                + CAST(adjustment_qty AS DECIMAL(21,0))
                = CAST(after_total_stock AS DECIMAL(21,0)))
        OR (adjustment_type = 'DECREASE'
            AND CAST(before_total_stock AS DECIMAL(21,0))
                - CAST(adjustment_qty AS DECIMAL(21,0))
                = CAST(after_total_stock AS DECIMAL(21,0)))
    ),
    CONSTRAINT chk_item_untouched_fields CHECK (
        execution_status <> 'SUCCEEDED'
        OR (before_reserved_stock = after_reserved_stock
            AND before_allocated_stock = after_allocated_stock
            AND before_locked_stock = after_locked_stock
            AND before_sold_stock = after_sold_stock)
    ),
    CONSTRAINT chk_item_available_before CHECK (
        CAST(before_total_stock AS DECIMAL(21,0))
        - CAST(before_reserved_stock AS DECIMAL(21,0))
        - CAST(before_allocated_stock AS DECIMAL(21,0))
        - CAST(before_locked_stock AS DECIMAL(21,0))
        = CAST(before_available_stock AS DECIMAL(21,0))
    ),
    CONSTRAINT chk_item_available_after CHECK (
        CAST(after_total_stock AS DECIMAL(21,0))
        - CAST(after_reserved_stock AS DECIMAL(21,0))
        - CAST(after_allocated_stock AS DECIMAL(21,0))
        - CAST(after_locked_stock AS DECIMAL(21,0))
        = CAST(after_available_stock AS DECIMAL(21,0))
    ),
    CONSTRAINT chk_item_ledger_on_success CHECK (
        execution_status <> 'SUCCEEDED' OR ledger_no IS NOT NULL
    )
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci
  COMMENT='库存调整明细表V1.1（设计草案，非可执行）';
```

> 用户建议的明细快照字段只含 `total/reserved/allocated`；本节按 DB-02／DB-05 已确认模型补入 `locked`／`sold` 与 `available` 快照（显式扩展，非静默替换）。混合方向由服务层在提交时拒绝：数据库 CHECK 只能校验单条明细自身方向，无法跨行比较主单方向。

### 11.5 执行记录表 DDL

每次执行尝试一条记录，不覆盖重试信息；`operation_no` 与 DB-08 共用；租约超时由恢复任务扫描并幂等重试。

```sql
CREATE TABLE inv_stock_adjustment_execution (
    id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键',
    execution_no VARCHAR(64) NOT NULL COMMENT '执行记录业务编号',
    adjustment_id BIGINT NOT NULL COMMENT '调整单ID',
    adjustment_no VARCHAR(64) NOT NULL COMMENT '调整单编号',
    attempt_no INT UNSIGNED NOT NULL COMMENT '第几次执行尝试，从1开始',
    operation_no VARCHAR(64) NOT NULL COMMENT 'DB-08操作编号，每次尝试独立生成',
    execution_status VARCHAR(32) NOT NULL DEFAULT 'PENDING'
        COMMENT 'PENDING/PROCESSING/SUCCEEDED/FAILED/CANCELLED',
    lease_owner VARCHAR(64) DEFAULT NULL COMMENT '执行任务持有者',
    lease_expire_at DATETIME(3) DEFAULT NULL COMMENT '租约到期时间，超时可被恢复',
    retry_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '已重试次数',
    started_at DATETIME(3) DEFAULT NULL COMMENT '开始执行时间',
    finished_at DATETIME(3) DEFAULT NULL COMMENT '结束时间',
    error_code VARCHAR(64) DEFAULT NULL COMMENT '错误码',
    error_message VARCHAR(500) DEFAULT NULL COMMENT '错误说明',
    result_summary VARCHAR(500) DEFAULT NULL COMMENT '执行结果摘要',
    version BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '乐观锁版本',
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3)
        ON UPDATE CURRENT_TIMESTAMP(3),

    PRIMARY KEY (id),
    UNIQUE KEY uk_execution_no (execution_no),
    UNIQUE KEY uk_adjustment_attempt (adjustment_id, attempt_no),
    KEY idx_status_lease (execution_status, lease_expire_at),
    KEY idx_operation_no (operation_no),

    CONSTRAINT chk_execution_status CHECK (
        execution_status IN ('PENDING','PROCESSING','SUCCEEDED','FAILED','CANCELLED')
    ),
    CONSTRAINT chk_execution_processing CHECK (
        execution_status <> 'PROCESSING'
        OR (lease_owner IS NOT NULL AND lease_expire_at IS NOT NULL
            AND started_at IS NOT NULL)
    ),
    CONSTRAINT chk_execution_succeeded CHECK (
        execution_status <> 'SUCCEEDED'
        OR (started_at IS NOT NULL AND finished_at IS NOT NULL
            AND finished_at >= started_at
            AND error_code IS NULL AND error_message IS NULL)
    ),
    CONSTRAINT chk_execution_failed CHECK (
        execution_status <> 'FAILED'
        OR (started_at IS NOT NULL AND finished_at IS NOT NULL
            AND finished_at >= started_at
            AND error_code IS NOT NULL)
    ),
    CONSTRAINT chk_execution_idle CHECK (
        execution_status NOT IN ('PENDING','CANCELLED')
        OR (lease_owner IS NULL AND lease_expire_at IS NULL
            AND started_at IS NULL AND finished_at IS NULL)
    ),
    CONSTRAINT chk_execution_time_order CHECK (
        started_at IS NULL OR finished_at IS NULL OR finished_at >= started_at
    )
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci
  COMMENT='库存调整执行记录表V1.1（设计草案，非可执行）';
```

> `request_hash` 只保存在 DB-08，本表只存 `operation_no` 引用（与 DB05-R-019 一致）。普通重试沿用本次尝试的 `operation_no` 并返回原结果；租约超时恢复使用派生自调整单号与 `attempt_no` 的**新** `operation_no`，并在执行前核对 DB-05 已有流水，避免“同键幂等返回导致卡死无法恢复”。租约超时、最大重试次数与人工介入阈值见 DB06-DEC-017。

### 11.6 事务、幂等与恢复规则

**同库本地事务顺序**：①前置 DB-08 幂等校验 → ②CAS 主单审批状态为 `APPROVED` 且执行状态 `NOT_STARTED → PROCESSING` → ③新建执行记录（带租约）→ ④按 `(owner_entity_id, warehouse_id, sku_id, stock_status)` 升序锁定／条件更新 DB-02 → ⑤追加 DB-05 流水（`STOCK_INCREASE`／`STOCK_DECREASE`，`source_document_type='STOCK_ADJUSTMENT'`、`source_document_no=adjustment_no`）→ ⑥更新明细 `ledger_no`／`SUCCEEDED` 与审计快照 → ⑦更新执行记录 `SUCCEEDED` → ⑧更新主表执行摘要 `SUCCEEDED`／`executed_at` → ⑨写 Outbox → ⑩提交。任一步失败整批回滚。

> **锁顺序说明（显式修正审查建议）**：审查建议按 `stock_account_id` 排序；为与 DB-02 DB-02 分册 §6.4／DB-02 分册 §6.7 和 DB-05 DB-05 分册 §9.11.2 的 `(owner_entity_id, warehouse_id, sku_id, stock_status)` 顺序一致、避免与预占流程形成死锁环，本版改用账户唯一键维度排序（同一调整单内主体与仓库固定，实际按 `sku_id`／`stock_status` 排序）。

**重复执行**：相同 `operation_no` + 相同请求内容 → 返回原执行结果，不再次操作库存；不同内容 → 拒绝并记异常。网络中断后重试走同一 DB-08 键，DB-05 的 `uk_operation_line` 兜底防重复流水。

**卡死恢复**：`PROCESSING` 记录带 `lease_expire_at`；恢复任务扫描过期租约，**使用新的 `operation_no`（由调整单号与 `attempt_no` 派生）**发起恢复执行，`attempt_no + 1`，并在执行前先按 `source_document_no = adjustment_no` 查询 DB-05 是否已有流水——已有则走快路径：补齐原执行记录的 `finished_at` 与主单 `executed_at`，再置为 `SUCCEEDED`，不新建尝试记录、不重复操作库存；无流水才新建尝试记录（`attempt_no + 1`）并重新执行。超过最大重试次数后置 `FAILED` 并转人工，不直接改主单为成功、不跳过库存校验。

**不可变**：提交后核心字段（主体、仓库、方向、明细）不得修改；执行成功后主表与明细均不得再改；纠错必须生成新的调整业务。提交人与审批人互斥由审批服务强制校验，特殊授权留审计（DB06-DEC-015）。

**事务边界警告**：以上本地事务假设 DB-02／05／06／08 在同一数据库。若未来拆库或拆服务，不得假设普通本地事务可跨服务保证原子性，须改用可靠消息与补偿机制（DB06-DEC-019）。

### 11.7 验收用例 DB06-AT-001～030

V1.0 的 18＋3 项按新状态与三表模型重写；新增项覆盖明细方向、执行记录与恢复。

| 编号 | 场景 | 预期 |
|---|---|---|
| DB06-AT-001 | 创建调整单 | 生成唯一 `adjustment_no` |
| DB06-AT-002 | 同一单混合多个仓库 | 拒绝 |
| DB06-AT-003 | 不同经营主体提交调整 | 归属隔离 |
| DB06-AT-004 | `NOT_SUBMITTED` 直接执行 | 拒绝 |
| DB06-AT-005 | `PENDING` 未审批直接执行 | 拒绝 |
| DB06-AT-006 | `REJECTED` 后执行 | 拒绝 |
| DB06-AT-007 | 无明细提交 | 拒绝（`item_count = 0`） |
| DB06-AT-008 | 调增库存 | DB-02 增加，DB-05 追加 `STOCK_INCREASE` |
| DB06-AT-009 | 调减超过可用库存 | 拒绝 |
| DB06-AT-010 | 调减不超过可用库存 | 成功，追加 `STOCK_DECREASE` |
| DB06-AT-011 | 重复执行同一调整单 | 返回原结果，不重复增减 |
| DB06-AT-012 | 执行中 DB-05 插入失败 | 整批回滚 |
| DB06-AT-013 | `SUCCEEDED` 后取消执行 | 拒绝 |
| DB06-AT-014 | 并发审批与撤回 | 仅一个合法转换 |
| DB06-AT-015 | 并发调整同一 SKU | 不超卖，库存不变量成立 |
| DB06-AT-016 | 修改已执行调整单 | 拒绝 |
| DB06-AT-017 | 来源单据追溯 | 可定位原始来源 |
| DB06-AT-018 | 跨商家查询调整单 | 无权访问 |
| DB06-AT-019 | 调减可行性含 `locked` | 冻结库存不可调减 |
| DB06-AT-020 | 草稿取消（`item_count=0`） | 允许，审批 `WITHDRAWN` |
| DB06-AT-021 | 执行失败 | 执行记录 `FAILED`，主单不得误标 `SUCCEEDED` |
| DB06-AT-022 | 明细混合调增与调减 | 提交时拒绝，须拆单 |
| DB06-AT-023 | 明细 `adjustment_qty <= 0` | CHECK 拒绝 |
| DB06-AT-024 | 明细账户与主体／仓库／SKU 不一致 | 服务层拒绝 |
| DB06-AT-025 | 明细 before/after 快照 | 与 DB-05 流水一致，方向 CHECK 通过 |
| DB06-AT-026 | 重试执行 | 返回原执行记录，不新增流水 |
| DB06-AT-027 | 租约超时恢复 | 使用新 `operation_no`；先查 DB-05：已有流水则补齐 `finished_at`／`executed_at` 走快路径，否则新建尝试、`attempt_no` 递增后执行 |
| DB06-AT-028 | 提交人即审批人 | 审批服务拒绝，特殊授权留审计 |
| DB06-AT-029 | 来源单据重复生成 | DB-08 幂等返回原调整单 |
| DB06-AT-030 | 提交后修改核心字段 | 拒绝 |

> 全部用例当前**未执行**；DB-05／DB-08 闭合与 MySQL 实测完成前不得标记通过。

### 11.8 待决策与进入 DB-07 的前置条件

V1.0 的 DB06-DEC-001～013 继续登记，其中 DEC-003／006／010／011 已由本节给出修订方案但仍未冻结。V1.1 新增：

| 编号 | 事项 | 当前建议／状态 |
|---|---|---|
| DB06-DEC-014 | 审批历史归属 | 归通用审批模块；若无该模块须补专门审批表后方可闭合 |
| DB06-DEC-015 | 审批人与提交人互斥 | 审批服务强制校验，特殊授权单独审计 |
| DB06-DEC-016 | 来源单据幂等键 | DB-08 键含来源类型／编号／业务场景，是否加数据库唯一约束待评估 |
| DB06-DEC-017 | 租约与重试阈值 | 超时时间、最大尝试次数、人工介入阈值待定 |
| DB06-DEC-018 | 明细冗余方向字段 | 本稿冗余 `adjustment_type` 以启用数据库方向 CHECK，服务层须校验与主单一致 |
| DB06-DEC-019 | 部署边界与事务 | 同库用本地事务；拆库/拆服务须改可靠消息与补偿 |

**进入 DB-07 的前置条件**（尚未满足）：完成 DB-06 V1.1 修订（本节）→ 明确主表／明细表／执行记录表关系 → 审批与执行状态分离 → 与 DB-02 库存模型一致 → 与 DB-05 流水类型与幂等规则一致 → 与 DB-08 幂等模型一致 → 补充并通过 DB06-AT 用例 → 完成目标 MySQL 8 DDL 验证。

---

## 附录：V1.0 主表初稿（已被上文 V1.1 取代，仅作追溯）

## 10. DB-06　库存调整单 `inv_stock_adjustment`

> **边界声明**：设计对象已确定，DB-06 V1.0 初稿完成，**待设计评审**；本节为设计草案，**非可执行 Flyway 脚本**。DB-06 依赖 DB-05 V1.1 修订闭合（P0 3 项／P1 4 项）、DB-08 幂等契约与 DB-10 异常／补偿机制，不因本表出稿而视为上述依赖已关闭。阶段 E、DB-03 专项评审与 DB-04 专项复核仍独立保留。

### 10.1 职责与边界

`inv_stock_adjustment` 只负责**调整单主表**：主信息、调整原因、审批与执行状态。调整明细（SKU、数量、调整前后数量、明细执行结果）另行设计，不塞进主表。

| 对象 | 归属 | 职责 |
|---|---|---|
| `inv_stock_adjustment` | DB-06 | 调整单主信息、原因、审批状态、执行状态 |
| 调整明细表 | 后续独立设计 | SKU、调整数量、调整前后数量、明细执行结果 |
| DB-02 `inv_stock_account` | 已有基线 | 当前销售库存余额 |
| DB-05 `inv_stock_ledger` | 已有草案，V1.1 待闭合 | 调整实际产生的库存变更流水 |
| DB-08 `inv_stock_operation` | 待对齐 | 防重复提交、重复审批执行、重复写流水 |

关键约束：一张调整单只允许一个经营主体、一个仓库下的多个 SKU；跨仓必须拆单；自营与第三方按 `owner_entity_id + business_entity_type` 隔离；审批通过不等于库存变更，执行成功才为完成；执行成功必须同事务满足 DB-02 更新、DB-05 流水、明细执行结果、DB-08 幂等记录与必要事件；不得直接修改 DB-05 历史流水；不得绕过 `reserved_stock`／`allocated_stock`／`locked_stock` 约束。

**依赖缺口**：调整明细表尚未设计，主表单独无法保证 `item_count` 准确、无明细提交拒绝与明细执行结果（DB06-AT-007 等）。本表在明细表与 DB-05／DB-08 闭合前仅为依赖待闭合的草案。

### 10.2 设计输入冲突登记 CONF-DB-005（DB-06 草案）

| # | 草案写法 | 本分册处理 | 依据 |
|---|---|---|---|
| 1 | ID 字段全用 `BIGINT UNSIGNED`、`version INT UNSIGNED` | 与 DB-02／03／05 对齐：共享 ID 改 `BIGINT`，版本改 `BIGINT UNSIGNED NOT NULL DEFAULT 0`；DB-04 遗留异型见 DB05-R-016，另登记 DB06-DEC-009 | DB-05 分册 §9.11.1；DB05-R-016 |
| 2 | 调增示例 `available = 100-20-10 = 70`，未含 `locked` | 改为 `available = total - reserved - allocated - locked`；调减门槛同口径，DB-05 V1.1 after 侧不变量兜底 | AGENTS.md 第 35 行；DB-02 分册 §6.2；DB-05 分册 §9.12 |
| 3 | 无 `tenant_id` | 补 `tenant_id BIGINT NOT NULL DEFAULT 1`，服务端填充 | DEC-INV-102；DB-02 分册 §6.3 |
| 4 | `chk_adjustment_item_count`：非 `DRAFT` 必须 `item_count > 0` | `CANCELLED` 可由空草稿直接取消，原 CHECK 会拒绝；改为 `DRAFT/CANCELLED` 允许 `>= 0`，其余 `> 0` | 草案自身矛盾 |
| 5 | §2 状态列举未含 `CANCELLED`，DDL 却列出 | 统一为 7 状态并给出完整迁移表；`REJECTED` 可重提、`APPROVED` 未执行可取消、`EXECUTING` 不得随意重置 | 本分册内部一致性 |
| 6 | 执行失败处理只写在待决策，未落结构 | 不设 `FAILED` 业务状态；失败保留执行异常记录与 `EXECUTING`，走 DB-08 幂等重试／DB-10 异常单与补偿，禁止直接置 `EXECUTED` | 用户 §2／§7；DEC-INV-114 |
| 7 | 调整明细“后续独立设计” | 本稿不臆造明细表；明确 DB-06 主表为依赖待闭合草案 | 用户 §8 |
| 8 | 调增映射 `STOCK_INCREASE`，调减未明示 | 明确调增→`STOCK_INCREASE`、调减→`STOCK_DECREASE`，不写 `INITIAL_INCREASE`；`source_document_type='STOCK_ADJUSTMENT'`、`source_document_no=adjustment_no` | DB-05 分册 §9.3／DB-05 分册 §9.12.1 |
| 9 | 幂等作用域未与 DB-08 对齐 | 执行幂等键由 DB-08 统一管理，`request_hash` 只在 DB-08；重复执行由状态 CAS + 幂等键双重防护 | DB05-R-019 |
| 10 | 跨仓／跨主体约束仅文字描述 | 数据库 CHECK 无法跨行约束；由服务层校验，主表只保存单一 `owner_entity_id + warehouse_id` | 用户 §1 |
| 11 | DB-05 第一轮审查未完成 | 保持“依赖待闭合”，不因 DB-06 出稿视为 DB-05 已关闭 | 用户 §8；DB-05 分册 §9.12 |
| 12 | **编号冲突**：原映射 `DB-06／07 = inv_physical_*`、`DB-09 = inv_stock_adjustment／inv_stock_count`，本次用户定义 `DB-06 = inv_stock_adjustment` | 已按用户明确定义将调整单改挂 DB-06、物理表改记 DB-07、`inv_stock_count` 暂留 DB-09；**这是设计对象确定，不是正式编号治理关闭**，须补编号变更记录并同步引用（DB06-DEC-013） | 用户 §标题／§8；AGENTS.md 第 27 行 |
| 13 | `CANCELLED` 分支未区分草稿取消／待审批撤回／已审批取消 | 用 `chk_adjustment_approval_provenance` 按三种来源分别约束提交与审批摘要 | 本轮复核 |
| 14 | 执行事务顺序漏 `EXECUTING` 步骤 | 补同事务 CAS `APPROVED → EXECUTING`，与 §10.3 状态机一致 | 本轮复核 |

> CONF-DB-005 只修正类型、公式、矛盾约束、状态与依赖表述；草案的 18 项验收用例、8 项待决策、索引方案与“审批／执行分离”原则均保留。

### 10.3 状态机

七状态：`DRAFT`（草稿）、`PENDING_APPROVAL`（待审批）、`REJECTED`（审批拒绝，可按规则重提）、`APPROVED`（审批通过待执行）、`EXECUTING`（执行中）、`EXECUTED`（执行成功，终态）、`CANCELLED`（已取消，终态）。

| 当前状态 | 目标状态 | 触发条件 |
|---|---|---|
| `DRAFT` | `PENDING_APPROVAL` | 提交审批 |
| `DRAFT` | `CANCELLED` | 草稿取消（允许 `item_count = 0`） |
| `PENDING_APPROVAL` | `APPROVED` | 审批通过 |
| `PENDING_APPROVAL` | `REJECTED` | 审批拒绝 |
| `PENDING_APPROVAL` | `CANCELLED` | 撤回 |
| `REJECTED` | `PENDING_APPROVAL` | 按规则重新提交（清除原拒绝摘要，完整历史归审批流程） |
| `APPROVED` | `EXECUTING` | 开始执行 |
| `APPROVED` | `CANCELLED` | 尚未执行且符合权限条件 |
| `EXECUTING` | `EXECUTED` | 执行成功 |

**不设 `FAILED` 业务状态**：执行失败保留 `EXECUTING` 与执行异常记录，走受控幂等重试或人工介入；是否回退到 `APPROVED` 须经专项审查定案（DB06-DEC-011），禁止直接置 `EXECUTED` 或随意重置状态掩盖失败。终态只有 `EXECUTED` 与 `CANCELLED`；`REJECTED` 为可重提中间态。

时间／人员字段一致性由数据库 CHECK 约束（见 10.4），完整审批节点与意见归审批流程体系，主表只保存流程引用与最终审批摘要。

### 10.4 字段与 DDL 草案（非可执行脚本）

字段分组：主标识 `id`／`adjustment_no`／`tenant_id`；账户维度 `owner_entity_id`／`business_entity_type`／`warehouse_id`；业务属性 `adjustment_type`／`reason_code`／`reason_desc`／`source_doc_type`／`source_doc_no`；状态 `status`／`item_count`／`approval_flow_no`；审批与执行摘要 `submitted_*`／`approved_*`／`rejected_*`／`executed_at`／`cancelled_*`；审计 `version`／`remark`／`created_*`／`updated_*`。不在主表保存 SKU 数量或账户余额快照。

```sql
CREATE TABLE inv_stock_adjustment (
    id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键，与DB-02主键同型',
    adjustment_no VARCHAR(64) NOT NULL COMMENT '库存调整单编号，全局唯一',
    tenant_id BIGINT NOT NULL DEFAULT 1 COMMENT '租户ID，服务端填充',

    owner_entity_id BIGINT NOT NULL COMMENT '库存归属经营主体，与DB-02一致',
    business_entity_type VARCHAR(32) NOT NULL COMMENT 'PLATFORM_SELF/MERCHANT',
    warehouse_id BIGINT NOT NULL COMMENT '调整所属仓库，与DB-02一致',

    adjustment_type VARCHAR(32) NOT NULL COMMENT 'INCREASE/DECREASE',
    reason_code VARCHAR(64) NOT NULL COMMENT '调整原因编码',
    reason_desc VARCHAR(500) DEFAULT NULL COMMENT '调整原因说明',
    source_doc_type VARCHAR(32) DEFAULT NULL COMMENT '来源单据类型',
    source_doc_no VARCHAR(64) DEFAULT NULL COMMENT '来源单据编号',

    status VARCHAR(32) NOT NULL DEFAULT 'DRAFT'
        COMMENT 'DRAFT/PENDING_APPROVAL/REJECTED/APPROVED/EXECUTING/EXECUTED/CANCELLED',
    item_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '调整明细行数，由明细维护逻辑保证',
    approval_flow_no VARCHAR(64) DEFAULT NULL COMMENT '审批流程编号',

    submitted_by BIGINT DEFAULT NULL COMMENT '提交人',
    submitted_at DATETIME(3) DEFAULT NULL COMMENT '提交时间',
    approved_by BIGINT DEFAULT NULL COMMENT '最终审批人',
    approved_at DATETIME(3) DEFAULT NULL COMMENT '最终审批时间',
    rejected_by BIGINT DEFAULT NULL COMMENT '拒绝人',
    rejected_at DATETIME(3) DEFAULT NULL COMMENT '拒绝时间',
    reject_reason VARCHAR(500) DEFAULT NULL COMMENT '拒绝原因',
    executed_at DATETIME(3) DEFAULT NULL COMMENT '执行成功时间',
    cancelled_by BIGINT DEFAULT NULL COMMENT '取消人',
    cancelled_at DATETIME(3) DEFAULT NULL COMMENT '取消时间',
    cancel_reason VARCHAR(500) DEFAULT NULL COMMENT '取消原因',

    version BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '乐观锁版本，与DB-02/03一致',
    remark VARCHAR(500) DEFAULT NULL COMMENT '备注',
    created_by BIGINT NOT NULL COMMENT '创建人',
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_by BIGINT DEFAULT NULL COMMENT '更新人',
    updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3)
        ON UPDATE CURRENT_TIMESTAMP(3),

    PRIMARY KEY (id),
    UNIQUE KEY uk_adjustment_no (adjustment_no),
    KEY idx_owner_status_created
        (owner_entity_id, business_entity_type, status, created_at),
    KEY idx_warehouse_status_created (warehouse_id, status, created_at),
    KEY idx_source_doc (source_doc_type, source_doc_no),
    KEY idx_approval_flow_no (approval_flow_no),

    CONSTRAINT chk_adjustment_type CHECK (adjustment_type IN ('INCREASE','DECREASE')),
    CONSTRAINT chk_adjustment_status CHECK (status IN (
        'DRAFT','PENDING_APPROVAL','REJECTED','APPROVED','EXECUTING','EXECUTED','CANCELLED'
    )),
    CONSTRAINT chk_adjustment_item_count CHECK (
        (status IN ('DRAFT','CANCELLED') AND item_count >= 0)
        OR (status NOT IN ('DRAFT','CANCELLED') AND item_count > 0)
    ),
    /* 提交／审批摘要与状态一致；CANCELLED 按 DRAFT／PENDING_APPROVAL／APPROVED 三种来源分别约束 */
    CONSTRAINT chk_adjustment_approval_provenance CHECK (
        (status = 'DRAFT'
            AND submitted_at IS NULL AND submitted_by IS NULL
            AND approved_at IS NULL AND approved_by IS NULL)
        OR (status IN ('PENDING_APPROVAL','REJECTED')
            AND submitted_at IS NOT NULL AND submitted_by IS NOT NULL
            AND approved_at IS NULL AND approved_by IS NULL)
        OR (status IN ('APPROVED','EXECUTING','EXECUTED')
            AND submitted_at IS NOT NULL AND submitted_by IS NOT NULL
            AND approved_at IS NOT NULL AND approved_by IS NOT NULL)
        OR (status = 'CANCELLED' AND cancelled_at IS NOT NULL
            AND (
                (submitted_at IS NULL AND submitted_by IS NULL
                    AND approved_at IS NULL AND approved_by IS NULL)
                OR (submitted_at IS NOT NULL AND submitted_by IS NOT NULL
                    AND approved_at IS NULL AND approved_by IS NULL)
                OR (submitted_at IS NOT NULL AND submitted_by IS NOT NULL
                    AND approved_at IS NOT NULL AND approved_by IS NOT NULL)
            ))
    ),
    CONSTRAINT chk_adjustment_reject CHECK (
        (status = 'REJECTED'
            AND rejected_at IS NOT NULL AND rejected_by IS NOT NULL
            AND reject_reason IS NOT NULL)
        OR (status <> 'REJECTED'
            AND rejected_at IS NULL AND rejected_by IS NULL
            AND reject_reason IS NULL)
    ),
    CONSTRAINT chk_adjustment_execute CHECK (
        (status = 'EXECUTED' AND executed_at IS NOT NULL)
        OR (status <> 'EXECUTED' AND executed_at IS NULL)
    ),
    CONSTRAINT chk_adjustment_cancel CHECK (
        (status = 'CANCELLED'
            AND cancelled_at IS NOT NULL AND cancelled_by IS NOT NULL
            AND cancel_reason IS NOT NULL)
        OR (status <> 'CANCELLED'
            AND cancelled_at IS NULL AND cancelled_by IS NULL
            AND cancel_reason IS NULL)
    )
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci
  COMMENT='库存调整单主表（设计草案，非可执行）';
```

**DDL 风险**：CHECK 尚未在目标 MySQL 8 小版本实测（环境与 DB-05 相同，见 DB-05 分册 §9.12.5）；`REJECTED` 重提时须清除拒绝摘要，完整审批历史仍由审批流程保存；跨仓、跨主体与明细数量一致性不能由本表 CHECK 表达，须服务层保证。

### 10.5 执行规则与事务边界

调增示例（含 `locked` 口径）：当前 `total=100、reserved=20、allocated=10、locked=0、available=70`，调增 30 → `total=130、available=100`，`reserved`／`allocated` 不变，追加 DB-05 `STOCK_INCREASE` 流水。

调减必须满足 `调减数量 <= available_stock = total - reserved - allocated - locked`；可用 70 申请调减 80 必须拒绝，不得扣减已预占、已分配或已冻结库存。DB-05 V1.1 的 `chk_stock_balance_after` 同时兜底禁止调减后出现 `reserved + allocated + locked > total`。

执行本地事务顺序：①校验调整单状态与审批结果 → ②校验经营主体、仓库、SKU 归属 → ③**在同一事务内 CAS 将调整单置为 `EXECUTING`**（`APPROVED → EXECUTING`，不拆成独立事务）→ ④按库存账户唯一键顺序锁定／条件更新 DB-02 → ⑤更新余额 → ⑥追加 DB-05 流水（`STOCK_INCREASE`／`STOCK_DECREASE`，`source_document_type='STOCK_ADJUSTMENT'`、`source_document_no=adjustment_no`）→ ⑦更新调整明细执行结果（明细表待设计）→ ⑧更新调整单为 `EXECUTED` → ⑨写 DB-08 幂等记录及 Outbox → ⑩提交。任一步失败整批回滚，不得留下“库存已变更但调整单未执行”或“调整单完成但无流水”。

重复执行由状态 CAS（`APPROVED → EXECUTING → EXECUTED`）与 DB-08 幂等键双重防护；`request_hash` 只在 DB-08 保存（DB05-R-019）。错误调整通过新的反向调整单或冲正业务处理，禁止修改 DB-05 历史流水。执行失败不置 `EXECUTED`、不新增 `FAILED`，保留异常记录并走受控重试或人工介入。

### 10.6 对账与依赖状态

| 依赖对象 | 状态 | 对账／衔接 |
|---|---|---|
| DB-02 账户 | 已有设计基线 | 调整执行更新余额，遵守新库存模型与不变量 |
| DB-03／DB-04 预占 | 已有草案，专项评审未完成 | 调整不得破坏预占／确认／释放数量关系 |
| DB-05 流水 | V1.1 第一轮审查待修正 | 按 `STOCK_INCREASE`／`STOCK_DECREASE` 追加；未闭合前 DB-06 仅为依赖草案 |
| DB-08 幂等 | 待对齐 | 执行幂等键、请求指纹、重复请求处理统一 |
| DB-10 异常／Outbox | 待设计 | 执行失败与补偿入口 |
| 调整明细表 | 待设计 | `item_count`、明细执行结果、调减可行性校验均依赖它 |

对账核对：DB-06 执行成功的调整单 ↔ DB-05 对应流水 ↔ DB-02 余额变动 ↔ DB-08 幂等记录；异常时建异常单与补偿业务单，禁止直接改历史流水。

### 10.7 索引与验收

索引沿用草案六项：主键、`uk_adjustment_no`、`idx_owner_status_created`、`idx_warehouse_status_created`、`idx_source_doc`、`idx_approval_flow_no`。未依据执行计划和数据分布评估，不提前加索引。

保留草案 DB06-AT-001～018，并补入三项本轮修正证据：

| 编号 | 场景 | 预期 |
|---|---|---|
| DB06-AT-019 | 调减可行性按 `available = total - reserved - allocated - locked` 计算 | 仅可用部分可调减，冻结库存不可调减 |
| DB06-AT-020 | 空草稿直接取消（`item_count = 0`、`CANCELLED`） | 插入／迁移成功（验证 `chk_adjustment_item_count` 修正） |
| DB06-AT-021 | 执行失败 | 保留 `EXECUTING` 与异常记录，不出现 `FAILED` 或被直接置 `EXECUTED` |

> DB06-AT-007（无明细拒绝）、AT-012（流水插入失败回滚）等依赖调整明细表与 DB-05／DB-08 闭合后才可真实执行验证，当前不得标记通过。

### 10.8 待决策事项 DB06-DEC-001～013

保留草案 DB06-DEC-001～008（是否必须审批、原因分类、执行原子性、多 SKU、修改规则、失败处理、盘点来源、编号服务），均**未冻结**。本轮补入：

| 编号 | 事项 | 建议／状态 |
|---|---|---|
| DB06-DEC-009 | ID 与版本字段类型统一 | DB-06 已按 DB-02 对齐；DB-04 遗留 `BIGINT UNSIGNED` 待统一评审（DB05-R-016） |
| DB06-DEC-010 | 状态—时间戳 CHECK | 已写入 DDL，待 MySQL 实测与状态机专项审查 |
| DB06-DEC-011 | 执行失败后的状态回退 | 失败保留 `EXECUTING` 与异常记录；是否受控回退 `APPROVED` 待定案 |
| DB06-DEC-012 | 调整明细表设计 | 尚未设计，是 DB-06 闭合的前置依赖 |
| DB06-DEC-013 | 表编号治理 | DB-06 改挂调整单、物理表改记 DB-07、`inv_stock_count` 暂留 DB-09；须补正式编号变更记录并同步引用，不视为已治理关闭 |

### 10.9 交付状态与下一步

V1.0 主表初稿已被 §11 的 V1.1 完整修订版取代（主表、明细表、执行记录表三表 + 双维状态 + DDL + 验收用例）。V1.0 的 7 状态单字段模型不再作为设计依据，保留在本章仅为追溯。
