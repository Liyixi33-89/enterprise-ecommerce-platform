# INVENTORY-DB-001 库存中心数据库设计

V1.0 设计草案 · 待评审 · 2026-12-10

| 属性 | 内容 |
|---|---|
| 文档编号 | INVENTORY-DB-001 |
| 状态 | 设计草案；**非可执行 Flyway 脚本** |
| 工程边界 | 七项前置阻塞**未关闭**；采用临时编号映射、显式决策引用、待确认项隔离 |
| 禁止事项 | 不得把未关闭事项伪装为正式冻结决策；不得据此直接建表或发布脚本 |
| 前序文档 | [INVENTORY-DB-001 设计提纲](INVENTORY-DB-001-设计提纲.md)（早期提纲，本文取代其设计结论） |
| 决策依据 | [DEC-INV-DECISIONS.md](../02-业务总体设计/DEC-INV-DECISIONS.md) 第 0.4／0.5／1.2 节 |

## 1. 设计目标

支持平台自营与第三方商家库存隔离、多仓库存、SKU 级账户、多 SKU 全量预占、单明细多仓拆分、支付确认、双账本、调整盘点、只追加流水、Outbox 事件与对账修复。

## 2. 临时编号映射与显式决策引用

**编号治理原则**：本文使用 `DB-01`～`DB-10` 作为表设计编号，**不新增、不覆盖任何 DEC-INV 编号**。引用决策时一律写明“草案编号／库内编号”与状态。

| 临时编号 | 表 | 显式决策引用（含状态） |
|---|---|---|
| DB-01 | `inv_warehouse` | DEC-INV(草案)-001 修正后冻结；AGENTS.md 基线“库存所有权 ≠ 仓库物理位置”；**仓库跨主体共享待确认** |
| DB-02 | `inv_stock_account` | DEC-INV(草案)-002 修正后冻结（唯一键含 tenant/status）；003／004 修正后冻结（total 模型与公式）；007 修正后冻结（reserved→allocated）；DEC-BIZ-005 **待正式关闭** |
| DB-03 | `inv_reservation` | DEC-INV(草案)-005／006 机制冻结；DEC-BIZ-006 数值已吸收、正式关闭待记录 |
| DB-04 | `inv_reservation_item` | 库内 DEC-INV-003 粒度口径已吸收、正式关闭待记录 |
| DB-05 | `inv_stock_ledger` | DEC-INV(草案)-013 只追加冻结；库内 DEC-INV-006 归档**待确认** |
| DB-06／07 | `inv_physical_*` | PREM-001：物理投影只读，不建第二套可写权威账本；WMS 权威归属**待确认** |
| DB-08 | `inv_stock_operation` | DEC-INV(草案)-011 幂等冻结 |
| DB-09 | `inv_stock_adjustment`／`inv_stock_count` | DEC-INV(草案)-014 冻结 |
| DB-10 | `inv_outbox_event`／`inv_stock_reconciliation` | DEC-INV(草案)-013／014 冻结 |

## 3. 待确认项隔离清单（不进入本轮 DDL）

以下事项**仅登记，不固化为字段、索引、约束或脚本**；其来源状态在上表显式标注。

| 隔离项 | 状态 | 本轮处理 |
|---|---|---|
| DEC-BIZ-005 正式关闭 | 待关闭 | 支付确认规则按 0.4 口径设计，但标注“引用待关闭决策”，实施前须补正式记录 |
| DEC-BIZ-006 30 分钟配置归属 | 数值已吸收、记录待形成 | 仅设计 `expire_time` 字段；**不写死 30 分钟**，配置归属不在 DDL 表达 |
| 库内 DEC-INV-003 单明细多仓 | 粒度已吸收、记录待形成 | DB-04 预留多行能力；首期开放范围不在本轮 DDL 固化 |
| 库内 DEC-INV-006 流水归档 | 待确认 | **不设计归档字段、归档表或归档任务** |
| 编号映射表正式化 | 待确认 | 本文用 DB-01～DB-10 临时编号；DEC-INV 编号治理完成后统一替换引用 |
| BUSINESS-ARCHITECTURE／ORDER-001 旧公式同步 | 待执行 | DDL 以本文 0.4 口径为准，不以旧文档为准；文档同步另行推进 |
| 物理库存权威归属（WMS vs 仓储模块） | 待确认 | DB-06／07 本轮不产出 DDL |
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

> 此项不是“重新讨论已冻结决策”：草案口径本身未获批准，本文仅执行已确认的 0.4 口径。

## 5. DB-01　仓库基础表 `inv_warehouse`

沿用用户草案表定义，字段与索引如下（待确认项按第 3 章隔离）：

```sql
CREATE TABLE inv_warehouse (
    id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键',
    warehouse_code VARCHAR(64) NOT NULL COMMENT '仓库编码',
    warehouse_name VARCHAR(128) NOT NULL COMMENT '仓库名称',
    business_entity_id BIGINT NOT NULL COMMENT '经营主体ID（语义待评审，见隔离清单）',
    warehouse_type VARCHAR(32) NOT NULL COMMENT '仓库类型',
    warehouse_status VARCHAR(32) NOT NULL COMMENT '仓库状态',
    country_code VARCHAR(16) DEFAULT NULL COMMENT '国家代码',
    province_code VARCHAR(32) DEFAULT NULL COMMENT '省份编码',
    city_code VARCHAR(32) DEFAULT NULL COMMENT '城市编码',
    address VARCHAR(512) DEFAULT NULL COMMENT '详细地址',
    is_default TINYINT NOT NULL DEFAULT 0 COMMENT '是否默认仓库',
    version BIGINT NOT NULL DEFAULT 0 COMMENT '乐观锁版本',
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3)
        ON UPDATE CURRENT_TIMESTAMP(3),
    PRIMARY KEY (id),
    UNIQUE KEY uk_entity_warehouse_code (business_entity_id, warehouse_code),
    KEY idx_entity_status (business_entity_id, warehouse_status),
    KEY idx_entity_type (business_entity_id, warehouse_type)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci
  COMMENT='库存仓库基础信息表';
```

- 枚举：`warehouse_type` = `SELF_OPERATED` / `MERCHANT` / `THIRD_PARTY` / `VIRTUAL`；`warehouse_status` = `ENABLED` / `DISABLED` / `CLOSED`。
- 约束：同主体编码唯一、不同主体可同编码；停用仓库不接受新预占；已有库存仓库关闭用 `warehouse_status = 'CLOSED'` 而非物理删除；不设跨模块数据库外键。
- 验收：DB01-AT-001～007（沿用用户草案）。

## 6. DB-02　销售库存账户表 `inv_stock_account`

### 6.1 定位与显式决策引用

库存中心对外提供可售库存的**唯一权威账户**。设计引用 DEC-INV(草案)-002／003／004／007（均为修正后冻结），并标注 DEC-BIZ-005 待正式关闭。字段模型见第 4 章 CONF-DB-001。

### 6.2 字段定义

| 字段 | 类型 | 说明 | 决策引用 |
|---|---|---|---|
| `id` | BIGINT | 主键 | — |
| `tenant_id` | BIGINT | 租户，首期单值由服务端填充 | DEC-INV-002 修正后冻结 |
| `owner_entity_id` | BIGINT | 库存所有权经营主体 | DEC-INV-001 修正后冻结 |
| `business_entity_type` | VARCHAR(32) | `PLATFORM_SELF` / `MERCHANT` | DEC-INV-001 |
| `merchant_id` | BIGINT NULL | 商家 ID，自营为空；非唯一键组成 | DEC-INV-002 |
| `warehouse_id` | BIGINT | 物理仓库 | DEC-INV-001／002 |
| `sku_id` | BIGINT | SKU | DEC-INV-002 |
| `stock_status` | VARCHAR(32) | 状态分区：`GOOD` / `DEFECTIVE` / `LOCKED` 等 | DEC-INV-002／016 |
| `total_stock` | BIGINT | 仓内实物在库，含预占与已支付待出库；**支付确认不减** | DEC-INV-003／007 |
| `reserved_stock` | BIGINT | 待支付预占 | DEC-INV-003 |
| `allocated_stock` | BIGINT | 已支付待出库占用 | DEC-INV-007 |
| `locked_stock` | BIGINT | 人工冻结／质检隔离／残次不可售 | DEC-INV-003／015 |
| `sold_stock` | BIGINT | 累计出库统计，不参与当前公式 | DEC-INV-003 |
| `version` | BIGINT | 乐观锁版本，每次变更递增 | DEC-INV-011 |
| `account_status` | VARCHAR(32) | `ACTIVE` / `FROZEN` / `DISABLED` | DEC-INV(草案)账户状态 |
| `created_at` / `updated_at` | DATETIME(3) | 创建／更新时间 | — |

**可售库存**：`available = total_stock - reserved_stock - allocated_stock - locked_stock`。采用 **STORED GENERATED COLUMN** 实现：应用不可独立写入，数据库随其他数量字段自动重算。本阶段不建索引；是否加索引须依据真实查询 SQL 与执行计划决定。该机制吸收自 DB-02 草案，但公式按冻结口径（含 `allocated_stock`），**不是**草案的 `on_hand - reserved - unavailable`。

### 6.3 DDL 草案（非可执行脚本）

```sql
CREATE TABLE inv_stock_account (
    id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键',
    tenant_id BIGINT NOT NULL DEFAULT 1 COMMENT '租户ID，服务端填充',
    owner_entity_id BIGINT NOT NULL COMMENT '库存所有权经营主体',
    business_entity_type VARCHAR(32) NOT NULL COMMENT 'PLATFORM_SELF / MERCHANT',
    merchant_id BIGINT NULL COMMENT '商家ID，自营为空',
    warehouse_id BIGINT NOT NULL COMMENT '仓库ID',
    sku_id BIGINT NOT NULL COMMENT 'SKU ID',
    stock_status VARCHAR(32) NOT NULL DEFAULT 'GOOD' COMMENT '库存状态分区',
    total_stock BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '仓内实物在库，含预占与已支付待出库',
    reserved_stock BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '待支付预占',
    allocated_stock BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '已支付待出库占用',
    locked_stock BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '冻结/质检/残次不可售',
    sold_stock BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '累计出库统计，不参与公式',
    available_stock BIGINT GENERATED ALWAYS AS (
        total_stock - reserved_stock - allocated_stock - locked_stock
    ) STORED COMMENT '可售库存（数据库生成列，不可独立写入）',
    version BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '乐观锁版本',
    account_status VARCHAR(32) NOT NULL DEFAULT 'ACTIVE' COMMENT 'ACTIVE/FROZEN/DISABLED',
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3)
        ON UPDATE CURRENT_TIMESTAMP(3),
    PRIMARY KEY (id),
    UNIQUE KEY uk_entity_warehouse_sku_status (
        tenant_id, owner_entity_id, warehouse_id, sku_id, stock_status
    ),
    KEY idx_owner_sku (tenant_id, owner_entity_id, sku_id),
    KEY idx_warehouse_sku (warehouse_id, sku_id),
    CONSTRAINT chk_stock_nonneg CHECK (
        total_stock >= 0 AND reserved_stock >= 0 AND allocated_stock >= 0
        AND locked_stock >= 0 AND sold_stock >= 0
    ),
    CONSTRAINT chk_occupied_le_total CHECK (
        reserved_stock + allocated_stock + locked_stock <= total_stock
    )
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci
  COMMENT='销售库存账户（权威账本）';
```

> MySQL 8.0.16 以下或不启用 CHECK 时，约束须由条件更新与应用层双重保证；不得因此允许负库存落库。

### 6.4 唯一索引与并发扣减

唯一索引采用 `(tenant_id, owner_entity_id, warehouse_id, sku_id, stock_status)`，而非草案的三列键：经营主体 + 仓库 + SKU 无法区分良品／残次／冻结分区，会与 DEC-INV-015 退货分类入库冲突。

并发扣减采用 MySQL 条件更新，**检查 `affectedRows = 1`**：

```sql
-- 预占：按 (owner_entity_id, warehouse_id, sku_id, stock_status) 固定顺序逐行执行
UPDATE inv_stock_account
   SET reserved_stock = reserved_stock + #{qty},
       version = version + 1,
       updated_at = NOW(3)
 WHERE tenant_id = #{tenantId}
   AND owner_entity_id = #{ownerEntityId}
   AND warehouse_id = #{warehouseId}
   AND sku_id = #{skuId}
   AND stock_status = 'GOOD'
   AND account_status = 'ACTIVE'
   AND total_stock - reserved_stock - allocated_stock - locked_stock >= #{qty};

-- 支付确认：reserved -> allocated，total 不变
UPDATE inv_stock_account
   SET reserved_stock = reserved_stock - #{qty},
       allocated_stock = allocated_stock + #{qty},
       version = version + 1,
       updated_at = NOW(3)
 WHERE ... AND reserved_stock >= #{qty};

-- 释放：reserved -q，可售由公式派生，不写独立列
UPDATE inv_stock_account
   SET reserved_stock = reserved_stock - #{qty},
       version = version + 1,
       updated_at = NOW(3)
 WHERE ... AND reserved_stock >= #{qty};

-- 仓库出库：allocated -> shipped，total 只减一次
UPDATE inv_stock_account
   SET allocated_stock = allocated_stock - #{qty},
       total_stock = total_stock - #{qty},
       sold_stock = sold_stock + #{qty},
       version = version + 1,
       updated_at = NOW(3)
 WHERE ... AND allocated_stock >= #{qty};
```

影响 0 行须区分库存不足／账户不存在／账户不可用；影响多于 1 行属数据异常，告警并阻断。死锁有限次数重试且保持原幂等键。

### 6.5 事务边界

| 操作 | 同事务写入 | 前置校验 |
|---|---|---|
| 批量预占 | `inv_stock_account` + DB-03 + DB-04 + DB-05 + DB-08 + DB-10 Outbox | 所有 SKU 可售充足，否则整批回滚 |
| 支付确认 | `inv_stock_account` + DB-03 + DB-04 + DB-05 + DB-10 Outbox | 支付权威事实；预占未释放；幂等 |
| 释放（含超时） | `inv_stock_account` + DB-03 + DB-04 + DB-05 + DB-10 Outbox | 先核实支付结果，未知则查单不释放 |
| 仓库出库 | `inv_stock_account` + DB-04 + DB-05 + DB-10 Outbox | 履约出库凭证、分配归属、防重复 |

跨交易／订单／券仍按 TRADE-001 Saga 编排；库存域内部为本地事务。

### 6.6 验收用例（DB-02 补充）

| 编号 | 场景 | 预期 |
|---|---|---|
| DB02-AT-001 | 创建自营库存账户 | `owner_entity_id` 绑定 `PLATFORM_SELF` |
| DB02-AT-002 | 创建商家库存账户 | 绑定 `MERCHANT` 及 `merchant_id` |
| DB02-AT-003 | 同主体同仓同 SKU 不同 `stock_status` | 允许并存（唯一键含状态分区） |
| DB02-AT-004 | 重复唯一键写入 | 拒绝 |
| DB02-AT-005 | 并发预占最后一件 | 仅一笔成功，无负库存 |
| DB02-AT-006 | 支付确认后查询 | `total_stock` 不变、`allocated_stock` +q、可售不回补 |
| DB02-AT-007 | 仓库出库后查询 | `allocated_stock -q`、`total_stock -q`、`sold_stock +q` |
| DB02-AT-008 | 取消释放预占 | `reserved_stock -q`，物理投影不变 |
| DB02-AT-009 | 账户 `FROZEN` 时预占 | 拒绝 |
| DB02-AT-010 | 不变量复核 | `total = available + reserved + allocated + locked` |
| DB02-AT-011 | 多账户全量预占 | 全部成功或全部回滚 |
| DB02-AT-012 | 并发预占超过库存 | 不超卖 |
| DB02-AT-013 | 转不可售时侵占已预占库存 | 拒绝 |
| DB02-AT-014 | 删除历史账户 | 禁止 |
| DB02-AT-015 | 库存更新与流水写入 | 同事务成功或失败 |

### 6.7 从 DB-02 草案吸收的工程细节（不采纳其数量模型）

用户提供的 DB-02 草案中，以下工程设计与冻结口径**不冲突**，已吸收进 6.2／6.3 及本节；其 `on_hand_qty / on_hand - reserved - unavailable / 支付同时减 on_hand 与 reserved` 口径仍按 CONF-DB-001 不采纳。

1. **存储类型**：数量字段采用 `BIGINT UNSIGNED`；生成列 `available_stock` 用有符号 `BIGINT` 以避免 UNSIGNED 减法下溢，合法性由 CHECK 与条件更新保证。禁止 `FLOAT`／`DOUBLE`。
2. **生成列机制**：`available_stock` 为 `STORED GENERATED COLUMN`，应用不可独立写入；本阶段**不建索引**。
3. **唯一索引审查**：`uk_entity_warehouse_sku_status` 为最重要约束，不允许降级为普通索引；不同经营主体可在同仓同 SKU 建账户，但应用层仍须校验仓库与经营主体归属关系，不能只依赖唯一键。
4. **死锁规避**：多账户按 `owner_entity_id → warehouse_id → sku_id` 升序更新；死锁有限次数重试且沿用原幂等键。
5. **事务内禁止外部调用**：不得在库存本地事务中调用支付、订单或外部 WMS API。
6. **业务幂等**：由业务标识 + 数据库唯一约束保证（DB-08），`version` 只做并发版本控制，不承担业务幂等。
7. **不删除账户**：不设 `deleted_at`，禁止物理删除历史账户；流水、预占明细与对账需要引用历史账户。
8. **初始化流程**：仓库收货 → 入库验收 → 物理账本增加 → 销售可售校验 → 销售账本增加 → 销售流水；两本账通过业务事件与补偿保持一致，不要求跨服务同事务。

**DB-02 待评审事项登记（不替业务决定）**：

| 编号 | 事项 | 本设计处理 | 状态 |
|---|---|---|---|
| DB02-R-001 | 账户创建时机 | 首次入库或初始化时创建 | 待确认 |
| DB02-R-002 | 空库存账户 | 建议允许，初始为 0 | 设计建议 |
| DB02-R-003 | 可售字段生成列 | 已采用，公式按冻结口径 | 设计建议 |
| DB02-R-004 | 额外账户状态字段 | 首期不增加（已有 `account_status`） | 设计建议 |
| DB02-R-005 | 数量业务上限 | 统一上限待定，防溢出 | 待确认 |
| DB02-R-006 | 物理同步销售账本时机 | 待仓储设计确认 | 待确认 |

## 7. DB-03　库存预占单 `inv_reservation`

> **暂缓提示**：按治理路线，DB-03 及后续表在阶段 A～E 完成前**暂停推进与复核**。本节为上一轮形成的初稿，不视为正式设计；其状态依赖 DEC-BIZ-006 与库内 DEC-INV-003 的正式关闭。

### 7.1 定位与显式决策引用

引用 DEC-INV(草案)-005／006（机制冻结，30 分钟数值已吸收、正式关闭待记录）、DEC-INV-011（幂等冻结）、DEC-INV(草案)-013／014。以下 DDL 为设计草案，非可执行脚本。

### 7.2 字段与 DDL 草案

| 字段 | 类型 | 说明 |
|---|---|---|
| `id` | BIGINT | 主键 |
| `reservation_no` | VARCHAR(64) | 预占单号，业务唯一 |
| `trade_no` / `parent_order_no` / `sub_order_no` | VARCHAR(64) | 交易、父订单、子订单关联 |
| `user_id` | BIGINT | 用户 |
| `caller_id` / `business_request_no` | VARCHAR(64) | 调用方与来源业务请求 |
| `idempotency_key` | VARCHAR(128) | 幂等键（与调用方组合唯一） |
| `reservation_status` | VARCHAR(32) | 控制状态：`RESERVED` / `CONFIRMED` / `RELEASED` / `EXPIRED` / `EXCEPTION` |
| `expire_time` | DATETIME(3) | 预占过期时间；**30 分钟不在表结构中硬编码** |
| `confirmed_at` / `released_at` | DATETIME(3) NULL | 确认／释放时间 |
| `version` | BIGINT UNSIGNED | 乐观锁版本 |
| `created_at` / `updated_at` | DATETIME(3) | 创建／更新时间 |

```sql
CREATE TABLE inv_reservation (
    id BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键',
    tenant_id BIGINT NOT NULL DEFAULT 1 COMMENT '租户ID，服务端填充',
    reservation_no VARCHAR(64) NOT NULL COMMENT '预占单号',
    trade_no VARCHAR(64) NOT NULL COMMENT '交易单号',
    parent_order_no VARCHAR(64) NULL COMMENT '父订单号',
    sub_order_no VARCHAR(64) NULL COMMENT '子订单号',
    user_id BIGINT NOT NULL COMMENT '用户ID',
    caller_id VARCHAR(64) NOT NULL COMMENT '调用方标识',
    business_request_no VARCHAR(64) NULL COMMENT '来源业务请求号',
    idempotency_key VARCHAR(128) NOT NULL COMMENT '幂等键',
    reservation_status VARCHAR(32) NOT NULL DEFAULT 'RESERVED'
        COMMENT 'RESERVED/CONFIRMED/RELEASED/EXPIRED/EXCEPTION',
    expire_time DATETIME(3) NOT NULL COMMENT '过期时间，配置值不硬编码',
    confirmed_at DATETIME(3) NULL COMMENT '确认时间',
    released_at DATETIME(3) NULL COMMENT '释放时间',
    version BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '乐观锁版本',
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3)
        ON UPDATE CURRENT_TIMESTAMP(3),
    PRIMARY KEY (id),
    UNIQUE KEY uk_reservation_no (reservation_no),
    UNIQUE KEY uk_caller_idempotency (caller_id, idempotency_key),
    KEY idx_trade_no (trade_no),
    KEY idx_expire_status (expire_time, reservation_status),
    KEY idx_order (parent_order_no, sub_order_no)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci
  COMMENT='库存预占单';
```

> **状态边界**：`reservation_status` 只表达整单生命周期控制；部分确认／部分释放／部分出库的进度由 DB-04 明细数量表达，**禁止用一列 status 表达全部业务进度**。

### 7.3 并发状态迁移（CAS）

支付确认与超时释放竞争时，由数据库条件更新裁决唯一合法迁移；冲突方进入 EXCEPTION 与异常协调，不直接重扣或重复释放。

```sql
-- 支付确认：仅 RESERVED 可迁移；影响 0 行说明已被释放/已确认，进入幂等或异常协调
UPDATE inv_reservation
   SET reservation_status = 'CONFIRMED',
       confirmed_at = NOW(3),
       version = version + 1
 WHERE reservation_no = #{reservationNo}
   AND reservation_status = 'RESERVED';

-- 取消释放：仅 RESERVED 可迁移
UPDATE inv_reservation
   SET reservation_status = 'RELEASED',
       released_at = NOW(3),
       version = version + 1
 WHERE reservation_no = #{reservationNo}
   AND reservation_status = 'RESERVED';

-- 超时释放：必须先核实支付权威结果，未知则查单不释放；仍用同一 CAS
UPDATE inv_reservation
   SET reservation_status = 'EXPIRED',
       released_at = NOW(3),
       version = version + 1
 WHERE reservation_no = #{reservationNo}
   AND reservation_status = 'RESERVED';
```

幂等：`uk_caller_idempotency` 保证重复请求返回原结果；`version` 只做版本控制，不承担业务幂等。

### 7.4 事务边界与隔离项

- 预占创建、支付确认、释放均与 DB-02／DB-04／DB-05／DB-08／DB-10 Outbox 同本地事务；事务内禁止外部 API 调用。
- **隔离**：30 分钟配置归属与正式关闭记录待形成，表只存 `expire_time`；库内 DEC-INV-006 流水归档未关闭，本表不设计归档字段；编号治理未完成时，决策引用按第 2 章临时编号执行。

### 7.5 验收用例（DB-03）

| 编号 | 场景 | 预期 |
|---|---|---|
| DB03-AT-001 | 相同调用方 + 幂等键重复预占 | 返回原预占单，不新建 |
| DB03-AT-002 | 不同调用方使用相同键 | 各自独立，不冲突 |
| DB03-AT-003 | 支付确认与取消并发 | 仅一个 CAS 成功，另一进入协调 |
| DB03-AT-004 | 超时任务到期但支付成功 | 不释放，状态保持 CONFIRMED |
| DB03-AT-005 | 重复支付确认事件 | 幂等返回，无新流水 |
| DB03-AT-006 | 已释放预占单支付成功 | 不直接恢复，进入 EXCEPTION 协调 |
| DB03-AT-007 | 多仓预占部分失败 | 整批回滚，无残留预占单 |
| DB03-AT-008 | `expire_time` 由配置写入 | 表结构无 30 分钟常量 |

## 8. 评审结论与下一步

DB-01／DB-02／DB-03 已形成设计草案，DB-02 的数量模型按 CONF-DB-001 采用冻结口径，工程细节吸收自用户草案。

**注意**：本文所有 DDL 均为设计草案，**未关闭事项已隔离，不得视为正式冻结结论，也不得直接执行**。下一步进入 **DB-04：库存预占明细 `inv_reservation_item`**，重点审查单明细多仓、数量守恒 `reserved + allocated + shipped + released = original` 与明细状态派生。
