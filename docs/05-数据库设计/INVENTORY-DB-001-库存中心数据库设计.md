# INVENTORY-DB-001 库存中心数据库设计

V1.0 设计草案 · 待评审 · 2026-12-10

| 属性 | 内容 |
|---|---|
| 文档编号 | INVENTORY-DB-001 |
| 状态 | 设计草案；**非可执行 Flyway 脚本** |
| 工程边界 | 八项前置阻塞已由阶段 E 验收关闭（8/8 `CLOSED`）；本表仍为设计草案，采用临时编号映射、显式决策引用、待确认项隔离 |
| 禁止事项 | 不得把未关闭事项伪装为正式冻结决策；不得据此直接建表或发布脚本 |
| 前序文档 | [INVENTORY-DB-001 设计提纲](INVENTORY-DB-001-设计提纲.md)（早期提纲，本文取代其设计结论） |
| 决策依据 | [DEC-INV-DECISIONS.md](../02-业务总体设计/DEC-INV-DECISIONS.md) 第 0.4／0.5／1.2 节 |

## 1. 设计目标

支持平台自营与第三方商家库存隔离、多仓库存、SKU 级账户、多 SKU 全量预占、单明细多仓拆分、支付确认、双账本、调整盘点、只追加流水、Outbox 事件与对账修复。

## 2. 临时编号映射与显式决策引用

**编号治理原则**：本文使用 `DB-01`～`DB-10` 作为表设计编号，**不新增、不覆盖任何 DEC-INV 编号**。引用决策时一律写明“草案编号／库内编号”与状态。

| 临时编号 | 表 | 显式决策引用（含状态） |
|---|---|---|
| DB-01 | `inv_warehouse` | DEC-INV-101 修正后冻结；AGENTS.md 基线“库存所有权 ≠ 仓库物理位置”；**仓库跨主体共享待确认** |
| DB-02 | `inv_stock_account` | DEC-INV-102 修正后冻结（唯一键含 tenant/status）；103／104 修正后冻结（total 模型与公式）；107 修正后冻结（reserved→allocated）；DEC-BIZ-005 已 `CONFIRMED`（非 CLOSED） |
| DB-03 | `inv_reservation` | DEC-INV-105／106／107／111 机制冻结；DEC-BIZ-006 数值已 `CONFIRMED`（非 CLOSED），阶段 E 已关闭；详见第 7 章与 CONF-DB-002 |
| DB-04 | `inv_reservation_item` | 库内 DEC-INV-003 首期受控多仓已 `CONFIRMED`（非 CLOSED），阶段 E 已关闭；详见第 8 章与 CONF-DB-003 |
| DB-05 | `inv_stock_ledger` | DEC-INV-113 只追加冻结；库内 DEC-INV-006 首期不归档已 `CONFIRMED`，周期仍 `PROPOSED`；详见第 9 章与 CONF-DB-004 |
| DB-06／07 | `inv_physical_*` | PREM-001：物理投影只读，不建第二套可写权威账本；WMS 权威归属**待确认** |
| DB-08 | `inv_stock_operation` | DEC-INV-111 幂等冻结 |
| DB-09 | `inv_stock_adjustment`／`inv_stock_count` | DEC-INV-114 冻结 |
| DB-10 | `inv_outbox_event`／`inv_stock_reconciliation` | DEC-INV-113／114 冻结 |

## 3. 待确认项隔离清单（不进入本轮 DDL）

以下事项**仅登记，不固化为字段、索引、约束或脚本**；其来源状态在上表显式标注。

| 隔离项 | 状态 | 本轮处理 |
|---|---|---|
| DEC-BIZ-005 正式关闭 | 阶段 B 已 `CONFIRMED`（非 CLOSED），阶段 E 已关闭 | 支付确认规则按 0.4 口径设计；仍标注“引用待关闭决策”，实施前须补 `CLOSED` 记录 |
| DEC-BIZ-006 30 分钟配置归属 | 阶段 B 已 `CONFIRMED`（非 CLOSED），阶段 E 已关闭 | 仅设计 `expire_time` 字段；**不写死 30 分钟**，配置归属不在 DDL 表达 |
| 库内 DEC-INV-003 单明细多仓 | 阶段 C 已 `CONFIRMED`（非 CLOSED），阶段 E 已关闭 | DB-04 预留多行能力；首期受控开放范围不在本轮 DDL 固化 |
| 库内 DEC-INV-006 流水归档 | 首期不归档已 `CONFIRMED`，周期仍 `PROPOSED` | **不设计归档字段、归档表或归档任务** |
| 编号映射表正式化 | 阶段 D 已完成引用切换，阶段 E 已关闭 | 本文用 DB-01～DB-10 临时编号；DEC-INV 引用已按治理表统一 |
| BUSINESS-ARCHITECTURE／ORDER-001／PROJECT-OVERVIEW 旧公式同步 | 阶段 D 已修订，阶段 E 已核对关闭 | DDL 以本文 0.4 口径为准，不以旧文档为准；修订记录见 `INVENTORY-DOC-SYNC-001` |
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

库存中心对外提供可售库存的**唯一权威账户**。设计引用 DEC-INV-102／103／104／107（均为修正后冻结），并标注 DEC-BIZ-005 待正式关闭。字段模型见第 4 章 CONF-DB-001。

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

| # | 草案写法 | 本文处理 | 依据 |
|---|---|---|---|
| 1 | `business_entity_id`（经营主体 ID） | 改为 `owner_entity_id` + `business_entity_type`（`PLATFORM_SELF`／`MERCHANT`）；与 DB-02 对齐 | DEC-INV-101 术语对齐；DB-02 §6.2 |
| 2 | ER 图 `INV_STOCK_ACCOUNT.on_hand_qty / reserved_qty` | 改为 `total_stock / reserved_stock / allocated_stock / locked_stock / sold_stock / available_stock` | CONF-DB-001；DEC-INV-103／104 |
| 3 | `CONFIRMED` 释义“支付确认，销售库存扣减完成” | 改为“支付确认，`reserved -q、allocated +q`，`total` 不变”；销售账本不在支付时减少 | DEC-INV-107／108；PREM-001 |
| 4 | 四状态、移除 `EXCEPTION` | 保留四状态；异常协调由 DB-10 异常单／补偿流水承载，不写入 `status`（与上一轮初稿的 `EXCEPTION` 状态差异在此登记，待评审 DB03-R-008） | DEC-INV-114；不隐式覆盖 |
| 5 | 字段名 `status` | 沿用本文 `reservation_status`，保持 §6／§7 一致 | 本文内部一致性 |
| 6 | `expires_at`／`reserved_at` | 沿用本文 `expire_time`／`reserved_at` | 本文内部一致性 |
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
| DB03-R-009 | `status` 与 `reservation_status` 命名 | 本文沿用 `reservation_status` | 设计建议 |
| DB03-R-010 | `expires_at` 与 `expire_time` 命名 | 本文沿用 `expire_time` | 设计建议 |
| DB03-R-011 | 支付成功但预占已释放的补偿策略 | 走支付与交易异常对账，库存中心不改终态、不恢复库存 | 待支付中心确认 |

### 7.12 交付状态

已输出：完整建表 DDL 草案、四状态终态约束、交易／父订单关联模型、三类状态迁移 SQL、幂等与并发仲裁、本地事务边界、22 项验收用例、CONF-DB-002 冲突登记、11 项待确认事项。

未输出／未完成：数据库实际执行验证、正式评审；`uk_trade_no`、异常状态承载方式、支付／超时业务裁决仍为待确认，不得固化为正式结论。阶段 E 阻塞验收已关闭（8/8 `CLOSED`，见 [STAGE-E-ACCEPTANCE-001](../02-业务总体设计/STAGE-E-ACCEPTANCE-001.md)）；DB-04 `inv_reservation_item` 初稿见第 8 章，其专项复核待 DB-03 评审结论；DB-05 已解锁。BLOCK-INV-004 的 DDL 未实测风险由责任人接受，须在实现阶段补测。

## 8. DB-04　库存预占明细 `inv_reservation_item`

> **边界声明**：本节为设计草案，**非可执行 Flyway 脚本**。按 [INVENTORY-DB-BLOCKER-CLOSURE-001](../02-业务总体设计/INVENTORY-DB-BLOCKER-CLOSURE-001.md) 的强制门禁，阶段 E 已通过并关闭、DB-03 三项评审尚未定论，因此 DB-04 **仅完成初稿整合，专项复核仍待评审结论**，DB-05 可启动。本节吸收用户提交的 DB-04 草案工程机制，并按已确认口径修正冲突项（CONF-DB-003）。

### 8.1 设计定位与边界

| 对象 | 职责 |
|---|---|
| DB-02 `inv_stock_account` | 销售库存账户，记录 `total/reserved/allocated/locked/sold` |
| DB-03 `inv_reservation` | 一次完整预占业务的主记录与控制状态 |
| DB-04 `inv_reservation_item` | 每个交易明细在各仓库的预占分配记录与数量 |
| DB-05 `inv_stock_ledger` | 销售库存账本变动流水（初稿见第 9 章） |
| DB-08 `inv_stock_operation` | 幂等操作记录 |

核心关系：一张 DB-03 主单对应多条 DB-04 明细；一个交易明细可对应多个仓库分配行；每条分配行只对应一个库存账户；同一 SKU 出现在订单多个明细行时按 `trade_item_no` 区分，不能只按 `sku_id` 合并。DB-04 不计算库存账户数量，也不负责订单状态。

### 8.2 设计输入冲突登记 CONF-DB-003（DB-04 草案）

| # | 草案写法 | 本文处理 | 依据 |
|---|---|---|---|
| 1 | §6.2 支付确认 `on_hand_qty - q，reserved_qty - q` | 改为 `reserved_stock -q，allocated_stock +q`，**`total_stock` 不变** | CONF-DB-001；DEC-INV-107／108；PREM-001 |
| 2 | `business_entity_id` | 改为 `owner_entity_id` + `business_entity_type` | DEC-INV-101 术语对齐 |
| 3 | 账户字段 `reserved_qty`、`expires_at`、`version INT` | 账户字段统一 `reserved_stock`；到期时间统一 `expire_time`；版本字段与 DB-02／03 保持 `BIGINT` | 本文 §6／§7 一致性 |
| 4 | `confirmed_qty` 释义“已确认扣减数量” | 释义为“已支付确认占用（对应账户 `allocated_stock`）”；物理出库不属于预占明细职责 | DEC-INV-107／108 |
| 5 | **CHECK 逻辑矛盾**：`confirmed_qty + released_qty = reserved_qty` 对**所有**行成立，同时要求 `RESERVED` 行两数量为 0 且 `reserved_qty > 0` → 明细行无法写入 | 通用约束改为 `confirmed_qty + released_qty <= reserved_qty`，终态精确相等由状态 CHECK 保证；新增验收 DB04-AT-027／028 | 草案自身矛盾，必须修正 |
| 6 | 明细状态“完全跟随主单”，DB04-R-001／002 标“待确认” | 数据模型保留多仓；状态跟随为设计建议但受 DB03-R-008 评审结论约束；原始 DEC-INV-003 已 `CONFIRMED`（非 CLOSED）：首期受控开放一明细多仓，不开放自动拆仓算法 | 阶段 C INVENTORY-DECISION-CLOSURE-002 |
| 7 | “下一步 DB-05” | 改为“DB-04 专项复核 → 阶段 E 复核 → DB-05（暂缓）”，遵守强制门禁 | INVENTORY-DB-BLOCKER-CLOSURE-001 |
| 8 | “项目文档同步 未执行” | 本轮已同步 INVENTORY-DB-001、README 与阶段 E 门禁记录 | 本轮修订 |
| 9 | “不使用冲突编号作为正式决策依据” | 保留该原则；引用统一为 `DEC-INV-110`／`DEC-INV-115` 与“库内原始 DEC-INV-003”，标注非 `CLOSED` | 阶段 A 治理表；阶段 D 引用切换 |

> CONF-DB-003 只修正术语、公式口径、矛盾约束与门禁顺序；草案的多仓粒度、26 项验收用例、对账规则等工程机制均保留。

### 8.3 明细粒度与数据模型

粒度：`一笔预占单 + 一个交易明细 + 一个仓库 + 一个 SKU = 一条预占分配记录`。

例如 `trade_item_no = TI-001` 需预占 SKU-A 共 10 件，分配到 WH-001（6 件）与 WH-002（4 件）：两条明细的 `trade_item_no` 相同、`requested_qty` 均为 10、`reserved_qty` 分别为 6／4，`stock_account_id` 分别关联不同账户。

要求：`Σ(同一交易明细的 reserved_qty) = requested_qty`。`requested_qty` 作为需求快照在同一交易明细的多条分配行中重复保存，值必须一致，由预占服务在同一事务内校验；是否改为分组表见 DB04-R-005。

### 8.4 明细状态机与数量约束

| 当前状态 | 目标状态 | 触发条件 |
|---|---|---|
| `RESERVED` | `CONFIRMED` | DB-03 主单确认成功 |
| `RESERVED` | `RELEASED` | DB-03 主单主动释放成功 |
| `RESERVED` | `EXPIRED` | DB-03 主单超时释放成功 |
| `CONFIRMED` / `RELEASED` / `EXPIRED` | 不允许迁移 | 终态 |

约束：明细不能脱离 DB-03 主单独立确认或释放；同一主单的明细在同一事务内迁移；不允许“主单已 `CONFIRMED`、部分明细仍 `RESERVED`”的已提交状态；不允许一条明细同时记录确认数量与释放数量。`EXPIRED` 表示资源**已实际释放**，非仅到达 `expire_time`。

| 状态 | `confirmed_qty` | `released_qty` |
|---|---|---|
| `RESERVED` | 0 | 0 |
| `CONFIRMED` | `reserved_qty` | 0 |
| `RELEASED` / `EXPIRED` | 0 | `reserved_qty` |

> 状态机为草案建议，最终须与 DB03-R-008（异常承载方式）评审结论对齐；数量字段为控制级粗粒度进度，物理出库进度不属于预占明细。

### 8.5 字段与 DDL 草案（非可执行脚本）

字段：`id`、`reservation_item_no`、`reservation_id`、`trade_item_no`、`order_item_id`（可空、后补绑定）、`owner_entity_id`、`business_entity_type`、`warehouse_id`、`sku_id`、`stock_account_id`、`requested_qty`、`reserved_qty`、`confirmed_qty`、`released_qty`、`status`、`version`、`reserved_at`、`confirmed_at`、`released_at`、`created_at`、`updated_at`。数量字段统一 `BIGINT UNSIGNED`，应用层须限制单笔上限防溢出。

```sql
CREATE TABLE inv_reservation_item (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键',
    reservation_item_no VARCHAR(64) NOT NULL COMMENT '预占明细业务编号',
    reservation_id BIGINT UNSIGNED NOT NULL COMMENT '预占主单ID',
    trade_item_no VARCHAR(64) NOT NULL COMMENT '交易明细业务编号，拆仓时一致',
    order_item_id BIGINT UNSIGNED DEFAULT NULL COMMENT '订单明细ID，订单创建后回填',
    owner_entity_id BIGINT UNSIGNED NOT NULL COMMENT '库存所有权经营主体',
    business_entity_type VARCHAR(32) NOT NULL COMMENT 'PLATFORM_SELF/MERCHANT',
    warehouse_id BIGINT UNSIGNED NOT NULL COMMENT '仓库ID',
    sku_id BIGINT UNSIGNED NOT NULL COMMENT 'SKU ID',
    stock_account_id BIGINT UNSIGNED NOT NULL COMMENT 'DB-02库存账户ID',
    requested_qty BIGINT UNSIGNED NOT NULL COMMENT '交易明细需求数量快照',
    reserved_qty BIGINT UNSIGNED NOT NULL COMMENT '本仓库预占数量',
    confirmed_qty BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '已支付确认占用（对应allocated_stock）',
    released_qty BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '已释放数量',
    status VARCHAR(24) NOT NULL COMMENT 'RESERVED/CONFIRMED/RELEASED/EXPIRED',
    version BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '乐观锁版本，不承担业务幂等',
    reserved_at DATETIME(3) NOT NULL COMMENT '预占时间',
    confirmed_at DATETIME(3) DEFAULT NULL COMMENT '确认时间',
    released_at DATETIME(3) DEFAULT NULL COMMENT '释放时间',
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
    PRIMARY KEY (id),
    UNIQUE KEY uk_reservation_item_no (reservation_item_no),
    UNIQUE KEY uk_reservation_trade_warehouse_sku
        (reservation_id, trade_item_no, warehouse_id, sku_id),
    KEY idx_reservation_status (reservation_id, status),
    KEY idx_trade_item (trade_item_no),
    KEY idx_order_item (order_item_id),
    KEY idx_stock_account (stock_account_id),
    KEY idx_entity_warehouse_sku (owner_entity_id, warehouse_id, sku_id),
    CONSTRAINT chk_reservation_item_status CHECK (
        status IN ('RESERVED','CONFIRMED','RELEASED','EXPIRED')
    ),
    CONSTRAINT chk_reservation_item_qty CHECK (
        requested_qty > 0 AND reserved_qty > 0
        AND reserved_qty <= requested_qty
        AND confirmed_qty <= reserved_qty AND released_qty <= reserved_qty
        AND confirmed_qty + released_qty <= reserved_qty
    ),
    CONSTRAINT chk_reservation_item_state_qty CHECK (
        (status = 'RESERVED' AND confirmed_qty = 0 AND released_qty = 0
            AND confirmed_at IS NULL AND released_at IS NULL)
        OR (status = 'CONFIRMED' AND confirmed_qty = reserved_qty AND released_qty = 0
            AND confirmed_at IS NOT NULL AND released_at IS NULL)
        OR (status IN ('RELEASED','EXPIRED') AND confirmed_qty = 0
            AND released_qty = reserved_qty AND confirmed_at IS NULL
            AND released_at IS NOT NULL)
    )
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci
  COMMENT='库存预占明细表（设计草案，非可执行）';
```

> **约束修正说明**：草案原 `confirmed_qty + released_qty = reserved_qty` 若在通用 CHECK 中对所有行强制，会与“`RESERVED` 行两数量为 0、`reserved_qty > 0`”冲突，导致任何 `RESERVED` 明细无法写入。本文改为通用 `<=`、终态由状态 CHECK 精确相等。CHECK 行为须在目标 MySQL 8 小版本验证，无符号加法溢出由应用层上限与条件更新共同防护。

不设物理外键（草案口径）：`reservation_id`／`stock_account_id` 由库存中心服务层维护引用完整性；若项目规范要求同域外键，须在评审统一调整（DB04-R-008）。

### 8.6 核心业务规则

1. **一明细多仓**：`Σ reserved_qty = requested_qty`；不足或超出均整笔失败，不允许需求 10 件只预占 8 件却把主单标成功。
2. **同 SKU 多交易明细不得混淆**：正常购买／赠品／不同营销分摊必须保留各自 `trade_item_no`，不能按 `sku_id` 汇总。
3. **经营主体与账户一致**：`owner_entity_id`／`warehouse_id`／`sku_id`／`stock_account_id` 必须与 DB-02 账户一致，禁止跨主体使用账户。
4. **订单明细绑定**：`order_item_id` 预占时可为空；订单创建后回填，已绑定相同值幂等成功、不同值拒绝并记录异常；不得因订单重试重复生成分配行。

### 8.7 核心事务设计

**创建预占**：校验交易明细 → 按分配策略计算各仓库数量 → 按 `owner_entity_id + warehouse_id + sku_id` 固定顺序锁定／条件更新 DB-02 全量预占 → 校验每条交易明细分配总量 = `requested_qty` → 批量插入 DB-04 → 写 DB-05 流水 → DB-08 幂等记录 → DB-03 置 `RESERVED` → Outbox。任一失败全回滚。

**支付确认**（以 DB-03 主单 `SELECT ... FOR UPDATE` 为入口，校验 `RESERVED`、支付事件有效且未处理过、明细完整）：

```sql
UPDATE inv_reservation_item
   SET status = 'CONFIRMED', confirmed_qty = reserved_qty,
       confirmed_at = CURRENT_TIMESTAMP(3), version = version + 1,
       updated_at = CURRENT_TIMESTAMP(3)
 WHERE reservation_id = ? AND status = 'RESERVED';

-- 销售库存账户：支付确认只转占用，total 不变
UPDATE inv_stock_account
   SET reserved_stock = reserved_stock - #{qty},
       allocated_stock = allocated_stock + #{qty},
       version = version + 1, updated_at = CURRENT_TIMESTAMP(3)
 WHERE id = ? AND reserved_stock >= #{qty};
```

账户更新受影响行数必须检查，任一失败整事务回滚；同事务写 DB-05 确认流水、DB-08 记录、DB-03 置 `CONFIRMED`、Outbox。**物理库存账本不在本事务再次扣减**，避免支付确认与实际出库重复扣减。

**主动／超时释放**（锁定主单、确认仍为 `RESERVED`；超时还须 `expire_time <= CURRENT_TIMESTAMP(3)`）：

```sql
UPDATE inv_reservation_item
   SET status = 'EXPIRED',  /* 主动释放为 RELEASED */
       released_qty = reserved_qty, released_at = CURRENT_TIMESTAMP(3),
       version = version + 1, updated_at = CURRENT_TIMESTAMP(3)
 WHERE reservation_id = ? AND status = 'RESERVED';

UPDATE inv_stock_account
   SET reserved_stock = reserved_stock - #{qty},
       version = version + 1, updated_at = CURRENT_TIMESTAMP(3)
 WHERE id = ? AND reserved_stock >= #{qty};
```

**并发裁决**：DB-04 不自行裁定，遵循 DB-03 主单状态机与支付中心业务裁决；先拿到主单锁不等于具备业务优先权；已释放预占不得直接确认；支付成功晚于库存释放时走交易补偿／退款，不通过改 DB-04 状态恢复库存；冲突记录支付事件、释放事件与处理结果供对账。该规则依赖 DB03-R-005，DB-04 不定案。

### 8.8 数据一致性校验与对账

| 编号 | 规则 | 校验位置 |
|---|---|---|
| DB04-INV-001 | `reserved_qty > 0` | 数据库约束 |
| DB04-INV-002 | `reserved_qty <= requested_qty` | 数据库约束 |
| DB04-INV-003 | `confirmed_qty + released_qty <= reserved_qty`，终态精确相等 | 数据库约束 |
| DB04-INV-004 | 同一交易明细各分配行 `requested_qty` 一致 | 服务层 |
| DB04-INV-005 | 同一交易明细 `Σ reserved_qty = requested_qty` | 服务层 |
| DB04-INV-006 | 明细账户匹配经营主体、仓库、SKU | 服务层 |
| DB04-INV-007 | 明细状态与主单状态一致 | 事务层与对账任务 |
| DB04-INV-008 | 一个分配行只确认或释放一次 | 状态机与幂等记录 |
| DB04-INV-009 | 同一交易明细同仓不重复分配 | 唯一索引 |
| DB04-INV-010 | 订单明细绑定后不可改绑 | 服务层 |

对账任务检查主单／明细数量与状态、DB-04 预占数量与 DB-02 账户变化、确认／释放数量与 DB-05 流水、分配总量与原始需求；异常时建异常单与补偿业务单，以反向流水修复，禁止直接改删历史明细。

### 8.9 索引设计

沿用草案七个索引：`uk_reservation_item_no`、`uk_reservation_trade_warehouse_sku`、`idx_reservation_status`（前缀 `reservation_id`，适合主单维度批量操作）、`idx_trade_item`、`idx_order_item`、`idx_stock_account`、`idx_entity_warehouse_sku`。不为覆盖所有查询随意加重复索引；实际上线前须依据执行计划与数据分布验证。

### 8.10 验收用例（DB-04）

沿用草案 DB04-AT-001～026，并补入约束修正证据：

| 编号 | 场景 | 预期 |
|---|---|---|
| DB04-AT-001～026 | 草案原 26 项（一明细多仓、数量守恒、同 SKU 多明细、账户匹配、状态迁移、绑定、并发、对账、溢出边界等） | 同草案 |
| **DB04-AT-027** | 插入 `RESERVED` 明细（`confirmed_qty = released_qty = 0`、`reserved_qty > 0`） | 插入成功（验证通用 CHECK 用 `<=` 而非 `=`） |
| **DB04-AT-028** | 支付成功后账户变化 | `reserved_stock -q`、`allocated_stock +q`、`total_stock` 不变；不出现 `on_hand_qty` 口径 |

### 8.11 待确认事项 DB04-R-001～008

| 编号 | 事项 | 当前建议／状态 | 状态来源 |
|---|---|---|---|
| DB04-R-001 | 一个交易明细是否允许多仓分配 | 数据模型支持多仓；首期受控开放一明细多仓（指定仓／商家指定仓／库存充足优先），非 CLOSED | 原始 DEC-INV-003 已 `CONFIRMED`（非 CLOSED），阶段 E 已关闭 |
| DB04-R-002 | 首期是否启用自动拆仓 | 仅上述三种策略；不开放就近仓／物流成本／负载均衡等自动拆仓算法 | 阶段 C 已确认范围，阶段 E 已关闭 |
| DB04-R-003 | `trade_item_no` 作为稳定交易明细标识 | 建议采用 | 待确认 |
| DB04-R-004 | `order_item_id` 后补绑定 | 建议允许 | 待确认 |
| DB04-R-005 | `requested_qty` 冗余快照 | 本初稿采用冗余快照 + 服务层一致性校验；如需数据库层强约束可增分组表 | 待评审 |
| DB04-R-006 | 明细状态完全跟随主单 | 建议首期完全跟随，须与 DB03-R-008 评审结论对齐 | 待确认 |
| DB04-R-007 | 同交易明细同仓是否允许多条 | 建议合并为一条（唯一键已如此设计） | 待确认 |
| DB04-R-008 | 物理外键策略 | 当前草案由服务层维护引用完整性 | 待统一 |

### 8.12 交付状态与下一步

已输出：表结构／字段／索引初稿、多仓分配模型、数量一致性规则、四状态明细状态机、三类事务流程、28 项验收用例、CONF-DB-003 冲突登记、8 项待确认事项。

未完成：MySQL DDL 执行验证、正式评审、DB-03 三项评审定论、DB-04 专项复核。阶段 E 阻塞已于 8/8 `CLOSED` 关闭，不再列为未完成项。

**下一步**：阶段 E 门禁已通过并关闭（8/8 `CLOSED`），DB-05 已按第 9 章出初稿；DB-03 三项评审定论与 DB-04 专项复核结果作为 `inv_stock_ledger` 定稿的设计输入。本节“下一步 DB-05”的草案表述与门禁顺序已对齐。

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

| # | 草案写法 | 本文处理 | 依据 |
|---|---|---|---|
| 1 | “开始编制 DB-05 不代表阶段 E 的 BLOCK-INV-001～008 已验收关闭”“前置事项仍按原门禁记录” | **与仓库正式记录冲突，不采纳该表述**：阶段 E 已 8/8 `CLOSED`、门禁通过、DB-05 已解锁；改为“DB-03 三项评审与 DB-04 专项复核结果作为设计输入，启动设计不代表评审通过” | [STAGE-E-ACCEPTANCE-001](../02-业务总体设计/STAGE-E-ACCEPTANCE-001.md)；README |
| 2 | `available = total - reserved - allocated` | 改为 `available = total - reserved - allocated - locked`；新增 `locked_stock_before/delta/after` 三组字段 | [AGENTS.md](../../AGENTS.md) 第 35 行；本文 §6.2；DEC-INV-103／104／115 |
| 3 | 变动矩阵无仓库出库、无冻结／解冻 | 补 `OUTBOUND`（`total -q、allocated -q、sold +q`）与 `LOCK_STOCK`／`UNLOCK_STOCK`（`locked ±q`），均按“建议类型、首期开放待评审”登记（DB05-R-010） | 本文 §6.3／6.4；DEC-INV-107／108／115 |
| 4 | 三组快照只覆盖 `total/reserved/allocated` | 补 `sold_stock_before/delta/after`，使快照覆盖全部会变化的 DB-02 数量字段 | 本文 §6.2 |
| 5 | 无 `tenant_id`、`stock_status`、`merchant_id` | 补三列并与 DB-02 账户维度对齐；`idx_owner_warehouse_sku_time` 增加 `stock_status`（是否冗余存储列见 DB05-R-011） | DEC-INV-102；本文 §6.4；§9.11.1 |
| 6 | DB05-R-007“归档受原始 DEC-INV-006 及阶段 E 约束，待评审” | 改为：首期不归档已 `CONFIRMED`，具体周期仍 `PROPOSED`；**不设计归档字段、归档表或归档任务**，阶段 E 已关闭不改变该周期状态 | [INVENTORY-DECISION-CLOSURE-002](../02-业务总体设计/INVENTORY-DECISION-CLOSURE-002.md)；DEC-INV-113 |
| 7 | 用 `DECIMAL(21,0)` 转换规避无符号余额与有符号变动相加；可用库存 CHECK | 保留草案写法，但明确登记为**待实测风险**：须在目标 MySQL 8 小版本验证 CHECK 对 UNSIGNED/SIGNED 混算、下溢、溢出与严格模式的行为 | DDL 风险登记；DB05-R-013 |
| 8 | `uk_operation_line = (operation_no, operation_line_no)`；同操作不同账户允许不同流水行 | 保留唯一键；`operation_line_no` 必须按 `operation_no + stock_account_id` 稳定派生，重试不得生成新行；与 DB-08 幂等键统一后方可冻结 | DEC-INV-111；DB05-R-012 |
| 9 | “支付确认不产生物理出库流水” | 保留并强化：支付确认仅转占用；**销售账本侧出库**另记 `OUTBOUND`，通过履约凭证与 WMS 流水关联，不是同一本账 | PREM-001；DEC-INV-108 |
| 10 | 28 项验收用例 | 保留原 28 项，另补 DB05-AT-029～033 覆盖新增字段／类型、竞争裁决与双账本边界 | 本轮修订 |

> CONF-DB-004 只修正门禁表述、公式口径、遗漏字段／类型与风险登记；草案的流水粒度、三组快照、来源单据追溯、只追加与反向冲正、对账分类等工程机制均保留。**草案明示“不代表所有类型首期开放”，本文延续该约束，不擅自宣布任何类型已获准上线。**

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
| DB05-R-002 | 业务类型编码 | 八类基础类型 + 本文补入的 `OUTBOUND`／`LOCK_STOCK`／`UNLOCK_STOCK`，共 11 类；首期开放范围未批准 | 待评审 |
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

> 审查结论：**P0 3 项、P1 4 项，初稿存在待修正项**。本轮仅修订 DB-05，**不进入 DB-06**；阶段 E 八项验收与 DB-03／DB-04 专项评审独立保留，不因本轮继续设计而视为通过。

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

**余额不变量**：审查建议的两条 CHECK 只覆盖 `reserved + allocated <= total`。按 DB-02 §6.3 `chk_occupied_le_total`，本文扩展为 **`reserved + allocated + locked <= total`**，并同时约束 `before` 与 `after` 两侧。`reserved >= 0`、`allocated >= 0` 由 `BIGINT UNSIGNED` 列类型保证；`before + delta >= 0` 由无符号列与 CHECK 共同保证，应用层仍须前置校验。调减超过可用库存、冻结侵占已预占／已占用库存，都会被 after 侧不变量与条件更新 `affectedRows` 拒绝。

**类型与变动方向绑定**：`chk_ledger_type_delta` 对 11 类流水逐一固定方向，未参与字段的 delta 必须为 0；`chk_payment_confirm_pair` 要求 `allocated_delta = -reserved_delta`；`chk_outbound_pair` 要求 `allocated_delta = total_delta` 且 `sold_delta = -total_delta`。审查举例的 `PAYMENT_CONFIRM` 配 `total_stock_delta = -5` 会被 `chk_ledger_type_delta` 拒绝；**但余额 CHECK 单独并不能识别该类语义错误**——例如同时令 `reserved -5、allocated +5` 时，三组余额与可用库存约束仍可全部成立。这正是 DB05-ISS-002 必须独立绑定类型与方向的原因（DB05-AT-035）。

对审查矩阵的两点**显式扩展**（不是静默替换）：

1. 审查矩阵基于用户初稿的 8 类；本文 CONF-DB-004 已补 `OUTBOUND`／`LOCK_STOCK`／`UNLOCK_STOCK`，方向矩阵同步扩展到 11 类，并补 `locked`／`sold` 两列。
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

**下一步**：按 §9.12.4 顺序完成 P0/P1 修订验证与评审 → 关闭 DB-05 专项审查 → 再评估 DB-06；本轮不进入 DB-06，DB-06～DB-10 仍受既定门禁约束，不因本表出稿而自动解锁。

## 10. 评审结论与下一步

DB-01～DB-05 已形成设计草案：DB-02 按 CONF-DB-001 采用冻结数量口径；DB-03 按 CONF-DB-002 修正术语／公式／状态并保留并发仲裁；DB-04 按 CONF-DB-003 修正支付确认 SQL、术语、CHECK 矛盾与门禁顺序；DB-05 按 CONF-DB-004 修正门禁表述、`locked_stock` 公式、遗漏的出库／冻结类型与归档状态，并保留只追加与反向冲正机制。DB-05 已完成三项后续核对（§9.11），并进入 V1.1 第一轮专项审查（§9.12）：P0 3 项、P1 4 项，DDL 已补余额不变量与类型—方向约束，但实测与评审未完成。

**注意**：本文所有 DDL 均为设计草案，**未关闭事项已隔离，不得视为正式冻结结论，也不得直接执行**；BLOCK-INV-001～008 已全部 `CLOSED`（见 [STAGE-E-ACCEPTANCE-001](../02-业务总体设计/STAGE-E-ACCEPTANCE-001.md)），阶段 E 门禁已通过。DB-05 专项审查仍为「待修正项」；本轮不进入 DB-06，DB-03 三项评审与 DB-04 专项复核结果仍是 DB-05 定稿的设计输入。
