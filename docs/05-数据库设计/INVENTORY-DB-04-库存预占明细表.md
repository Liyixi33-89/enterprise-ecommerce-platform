# DB-04 库存预占明细 inv_reservation_item

> 本文由 [INVENTORY-DB-001 库存中心数据库设计](INVENTORY-DB-001-库存中心数据库设计.md) 按表拆分；内容为原第 8 章，保留原章节编号以便交叉引用。DDL 均为设计草案，**非可执行 Flyway 脚本**。

## 8. DB-04　库存预占明细 `inv_reservation_item`

> **边界声明**：本节为设计草案，**非可执行 Flyway 脚本**。按 [INVENTORY-DB-BLOCKER-CLOSURE-001](../02-业务总体设计/INVENTORY-DB-BLOCKER-CLOSURE-001.md) 的强制门禁，阶段 E 已通过并关闭、DB-03 三项评审尚未定论，因此 DB-04 **仅完成初稿整合，专项复核仍待评审结论**，DB-05 可启动。本节吸收用户提交的 DB-04 草案工程机制，并按已确认口径修正冲突项（CONF-DB-003）。

### 8.1 设计定位与边界

| 对象 | 职责 |
|---|---|
| DB-02 `inv_stock_account` | 销售库存账户，记录 `total/reserved/allocated/locked/sold` |
| DB-03 `inv_reservation` | 一次完整预占业务的主记录与控制状态 |
| DB-04 `inv_reservation_item` | 每个交易明细在各仓库的预占分配记录与数量 |
| DB-05 `inv_stock_ledger` | 销售库存账本变动流水（初稿见 DB-05 分册） |
| DB-08 `inv_stock_operation` | 幂等操作记录 |

核心关系：一张 DB-03 主单对应多条 DB-04 明细；一个交易明细可对应多个仓库分配行；每条分配行只对应一个库存账户；同一 SKU 出现在订单多个明细行时按 `trade_item_no` 区分，不能只按 `sku_id` 合并。DB-04 不计算库存账户数量，也不负责订单状态。

### 8.2 设计输入冲突登记 CONF-DB-003（DB-04 草案）

| # | 草案写法 | 本分册处理 | 依据 |
|---|---|---|---|
| 1 | §6.2 支付确认 `on_hand_qty - q，reserved_qty - q` | 改为 `reserved_stock -q，allocated_stock +q`，**`total_stock` 不变** | CONF-DB-001；DEC-INV-107／108；PREM-001 |
| 2 | `business_entity_id` | 改为 `owner_entity_id` + `business_entity_type` | DEC-INV-101 术语对齐 |
| 3 | 账户字段 `reserved_qty`、`expires_at`、`version INT` | 账户字段统一 `reserved_stock`；到期时间统一 `expire_time`；版本字段与 DB-02／03 保持 `BIGINT` | DB-02 分册 §6／§7 一致性 |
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

> **约束修正说明**：草案原 `confirmed_qty + released_qty = reserved_qty` 若在通用 CHECK 中对所有行强制，会与“`RESERVED` 行两数量为 0、`reserved_qty > 0`”冲突，导致任何 `RESERVED` 明细无法写入。本分册改为通用 `<=`、终态由状态 CHECK 精确相等。CHECK 行为须在目标 MySQL 8 小版本验证，无符号加法溢出由应用层上限与条件更新共同防护。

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

**下一步**：阶段 E 门禁已通过并关闭（8/8 `CLOSED`），DB-05 分册已出初稿；DB-03 三项评审定论与 DB-04 专项复核结果作为 `inv_stock_ledger` 定稿的设计输入。本节“下一步 DB-05”的草案表述与门禁顺序已对齐。
