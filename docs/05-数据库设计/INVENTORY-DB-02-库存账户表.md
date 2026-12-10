# DB-02 销售库存账户表 inv_stock_account

> 本文由 [INVENTORY-DB-001 库存中心数据库设计](INVENTORY-DB-001-库存中心数据库设计.md) 按表拆分；内容为原第 6 章，保留原章节编号以便交叉引用。DDL 均为设计草案，**非可执行 Flyway 脚本**。

## 6. DB-02　销售库存账户表 `inv_stock_account`

### 6.1 定位与显式决策引用

库存中心对外提供可售库存的**唯一权威账户**。设计引用 DEC-INV-102／103／104／107（均为修正后冻结），并标注 DEC-BIZ-005 待正式关闭。字段模型见总览 §4 CONF-DB-001。

### 6.2 字段定义

| 字段 | 类型 | 说明 | 决策引用 |
|---|---|---|---|
| `id` | BIGINT | 主键 | — |
| `tenant_id` | BIGINT | 租户，首期单值由服务端填充 | DEC-INV-102 修正后冻结 |
| `owner_entity_id` | BIGINT | 库存所有权经营主体 | DEC-INV-101 修正后冻结 |
| `business_entity_type` | VARCHAR(32) | `PLATFORM_SELF` / `MERCHANT` | DEC-INV-101 |
| `merchant_id` | BIGINT NULL | 商家 ID，自营为空；非唯一键组成 | DEC-INV-102 |
| `warehouse_id` | BIGINT | 物理仓库 | DEC-INV-101／102 |
| `sku_id` | BIGINT | SKU | DEC-INV-102 |
| `stock_status` | VARCHAR(32) | 状态分区：`GOOD` / `DEFECTIVE` / `LOCKED` 等 | DEC-INV-102／116 |
| `total_stock` | BIGINT | 仓内实物在库，含预占与已支付待出库；**支付确认不减** | DEC-INV-103／107 |
| `reserved_stock` | BIGINT | 待支付预占 | DEC-INV-103 |
| `allocated_stock` | BIGINT | 已支付待出库占用 | DEC-INV-107 |
| `locked_stock` | BIGINT | 人工冻结／质检隔离／残次不可售 | DEC-INV-103／115 |
| `sold_stock` | BIGINT | 累计出库统计，不参与当前公式 | DEC-INV-103 |
| `version` | BIGINT | 乐观锁版本，每次变更递增 | DEC-INV-111 |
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

唯一索引采用 `(tenant_id, owner_entity_id, warehouse_id, sku_id, stock_status)`，而非草案的三列键：经营主体 + 仓库 + SKU 无法区分良品／残次／冻结分区，会与 DEC-INV-115 退货分类入库冲突。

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
