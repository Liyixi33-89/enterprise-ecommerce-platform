# DB-01 仓库基础表 inv_warehouse

> 本文由 [INVENTORY-DB-001 库存中心数据库设计](INVENTORY-DB-001-库存中心数据库设计.md) 按表拆分；内容为原第 5 章，保留原章节编号以便交叉引用。DDL 均为设计草案，**非可执行 Flyway 脚本**。

## 5. DB-01　仓库基础表 `inv_warehouse`

沿用用户草案表定义，字段与索引如下（待确认项按总览 §3 隔离清单）：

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
