# 大型电商交易与订单履约系统

Enterprise E-Commerce Transaction & Fulfillment Platform

- 基线版本：V1.0 · 2026-12-10。
- 当前阶段：第二阶段（业务总体设计）已形成修订稿，**第三阶段核心域 PRD 进行中**。
- 经营模式：DEC-BIZ-001 已确认——**平台自营 + 第三方多商家**。
- 架构：React / TypeScript 多端 + Java 21 / Spring Boot 3 模块化单体；MySQL 8 为交易权威数据源，Redis 不参与交易提交判定。
- 当前交付：总体 PRD、业务总体设计、正式决策记录、交易中心 PRD、文档检查脚本。**尚未交付数据库 DDL、应用代码、接口实现或部署配置。**

## 开发入口

1. 阅读 [AGENTS.md](AGENTS.md)。
2. 阅读 [PROJECT-OVERVIEW](docs/01-项目总体规划/PROJECT-OVERVIEW.md) 明确范围与不变量。
3. 阅读 [BUSINESS-ARCHITECTURE](docs/02-业务总体设计/BUSINESS-ARCHITECTURE.md) 与 [DECISION-RECORDS](docs/02-业务总体设计/DECISION-RECORDS.md)，以 DEC-BIZ-001 为经营主体模型基线。
4. 按领域领取 PRD：当前已完成 [TRADE-001 交易中心](docs/03-核心业务中心PRD/TRADE-001-交易中心PRD.md)。
5. 先核对 OPEN 决策，再写数据库、接口与代码；未关闭的决策不得在 DDL 中固化。

## 文档索引

| 分类 | 文档 | 状态与职责 |
|---|---|---|
| 总体规划 | [PROJECT-OVERVIEW](docs/01-项目总体规划/PROJECT-OVERVIEW.md) | 已完成：原始范围、15 个业务模块、业务闭环、不变量 |
| 业务总体设计 | [BUSINESS-ARCHITECTURE](docs/02-业务总体设计/BUSINESS-ARCHITECTURE.md) | 已完成：参与主体、领域边界、订单层级、库存/支付/履约/售后规则 |
| 决策记录 | [DECISION-RECORDS](docs/02-业务总体设计/DECISION-RECORDS.md) | 已完成：DEC-BIZ-001 关闭；经营主体、商品/库存/资金归属修订 |
| 决策记录 | [DEC-INV-001～016 正式决策记录](docs/02-业务总体设计/DEC-INV-DECISIONS.md) | 已完成：草案 16 项逐项裁决；编号待按治理表切换，暂不可作无歧义引用 |
| 决策记录 | [INVENTORY-DECISION-MAPPING-001](docs/02-业务总体设计/INVENTORY-DECISION-MAPPING-001.md) | 阶段 A 产物，`PROPOSED`：原始 6 项保留，草案 16 项拟迁 DEC-INV-101～116 |
| 决策记录 | [BUSINESS-DECISION-CLOSURE-001](docs/02-业务总体设计/BUSINESS-DECISION-CLOSURE-001.md) | 阶段 B 产物，`CONFIRMED`：DEC-BIZ-005／006 已确认，非 CLOSED |
| 决策记录 | [INVENTORY-DECISION-CLOSURE-002](docs/02-业务总体设计/INVENTORY-DECISION-CLOSURE-002.md) | 阶段 C 产物，`CONFIRMED`：原始 DEC-INV-003／006 已确认，非 CLOSED |
| 核心域 PRD | [TRADE-001 交易中心](docs/03-核心业务中心PRD/TRADE-001-交易中心PRD.md) | 已完成：交易规则、金额分摊、编排、状态机、补偿、接口与验收 |
| 核心域 PRD | [ORDER-001 订单中心](docs/03-核心业务中心PRD/ORDER-001-订单中心PRD.md) | 规划中：订单层级与状态机 |
| 核心域 PRD | [INVENTORY-001 库存中心](docs/03-核心业务中心PRD/INVENTORY-001-库存中心PRD.md) | 规划中：库存所有权与并发控制 |
| 核心域 PRD | [PAYMENT-001 支付中心](docs/03-核心业务中心PRD/PAYMENT-001-支付中心PRD.md) | 规划中：支付单、资金分摊、退款 |
| 核心域 PRD | [FULFILLMENT-001 履约中心](docs/03-核心业务中心PRD/FULFILLMENT-001-履约中心PRD.md) | 规划中：仓库分配、履约、发货 |
| 核心域 PRD | [AFTERSALE-001 售后中心](docs/03-核心业务中心PRD/AFTERSALE-001-售后中心PRD.md) | 规划中：退款、退货、换货 |
| 核心域 PRD | [SETTLEMENT-001 结算中心](docs/03-核心业务中心PRD/SETTLEMENT-001-结算中心PRD.md) | 规划中：佣金、结算、对账 |
| 领域模型 | [核心实体关系](docs/04-领域模型/CORE-ENTITY-RELATIONSHIPS.md) | 规划中 |
| 领域模型 | [订单状态机](docs/04-领域模型/ORDER-STATE-MACHINE.md) | 规划中 |
| 领域模型 | [库存状态机](docs/04-领域模型/INVENTORY-STATE-MACHINE.md) | 规划中 |
| 数据库设计 | [数据库总览](docs/05-数据库设计/DATABASE-OVERVIEW.md) | 规划中 |
| 数据库设计 | [表设计](docs/05-数据库设计/TABLE-DESIGN.md) | 规划中 |
| 数据库设计 | [INVENTORY-DB-001 库存中心数据库设计](docs/05-数据库设计/INVENTORY-DB-001-库存中心数据库设计.md) | 设计草案：临时编号映射 + 显式决策引用 + 待确认项隔离；DB-01／DB-02 已出稿，**非可执行脚本** |
| 数据库设计 | [INVENTORY-DB-001 设计提纲](docs/05-数据库设计/INVENTORY-DB-001-设计提纲.md) | 早期提纲，已被上者取代，仅作追溯 |

## 目标目录结构

```text
docs/
├── 01-项目总体规划/
│   └── PROJECT-OVERVIEW.md
├── 02-业务总体设计/
│   ├── BUSINESS-ARCHITECTURE.md
│   └── DECISION-RECORDS.md
├── 03-核心业务中心PRD/
│   ├── TRADE-001-交易中心PRD.md
│   ├── ORDER-001-订单中心PRD.md
│   ├── INVENTORY-001-库存中心PRD.md
│   ├── PAYMENT-001-支付中心PRD.md
│   ├── FULFILLMENT-001-履约中心PRD.md
│   ├── AFTERSALE-001-售后中心PRD.md
│   └── SETTLEMENT-001-结算中心PRD.md
├── 04-领域模型/
│   ├── CORE-ENTITY-RELATIONSHIPS.md
│   ├── ORDER-STATE-MACHINE.md
│   └── INVENTORY-STATE-MACHINE.md
└── 05-数据库设计/
    ├── DATABASE-OVERVIEW.md
    └── TABLE-DESIGN.md
```

标为「规划中」的文件仅含状态、依赖与范围占位，不代表该中心设计已完成或可据此开发。

## 当前 OPEN 决策（禁止在 DDL 中擅自固化）

| 编号 | 事项 | 状态 |
|---|---|---|
| DEC-BIZ-002 | 订单层级：交易单是否独立实体 | 建议确定，未关闭 |
| DEC-BIZ-003 | 支付方式：统一支付 / 分单支付 | 待确认 |
| DEC-BIZ-005 | 库存扣减时点与口径精确化 | `CONFIRMED`（非 CLOSED）：支付确认 `reserved -q、allocated +q`，original 为“建议确定，未关闭”，见 [BUSINESS-DECISION-CLOSURE-001](docs/02-业务总体设计/BUSINESS-DECISION-CLOSURE-001.md) |
| DEC-BIZ-006 | 订单超时时间：30 分钟改为必填配置 | `CONFIRMED`（非 CLOSED）：首期默认 30 分钟为可配置值、不硬编码，original 为“待确认”，见 [BUSINESS-DECISION-CLOSURE-001](docs/02-业务总体设计/BUSINESS-DECISION-CLOSURE-001.md) |
| DEC-INV 编号冲突 | 草案 16 项与库内 INVENTORY-001 的 6 项共用 DEC-INV 编号 | P0 阻塞，需评审择一重编号 |
| DEC-INV 公式修正 | 用户已确认“整体认可但有部分决策需修改”：草案 `on_hand` 模型不获批准，以库内 PRD 的 `total/reserved/allocated/locked` 为准 | P0 阻塞，冻结范围见 [正式决策记录](docs/02-业务总体设计/DEC-INV-DECISIONS.md) 第 0.4 节 |
| 基线同步 | 兄弟项目 `enterprise-ecommerce-platform` 的 ADR-001 仍记载“首期单平台自营”，需新开 ADR 同步 DEC-BIZ-001 | 需授权 |

库存中心 DDL 前置阻塞共 **八项（BLOCK-INV-001～008）**，详见 [正式决策记录](docs/02-业务总体设计/DEC-INV-DECISIONS.md) 第 1.2 节及治理路线；其中 BLOCK-INV-008 为 PROJECT-OVERVIEW 旧公式同步。阶段 A（编号治理）与阶段 B（DEC-BIZ-005／006 决策确认）已出草案，但**所有阻塞仍为 OPEN**。BUSINESS-ARCHITECTURE、ORDER-001、PROJECT-OVERVIEW 的旧公式须按 PREM-001 校正，**不得**按“双账本按支付扣销售账本”口径同步。**DB-03～DB-10 暂缓**，DB-01／DB-02 保留为待复核草案。

## 当前可执行检查

在项目根目录运行（Python 3.10+，无第三方依赖）：

```powershell
python scripts/verify_docs.py
```

仅检查必备文档、本地 Markdown 链接和关键基线锚点；不验证应用、数据库或业务正确性。

## 下一步

1. 关闭 DEC-BIZ-002 / DEC-BIZ-003，并新开 ADR 同步混合经营基线。
2. 输出 ORDER-001 订单中心 PRD。
3. 输出 INVENTORY-001、PAYMENT-001 PRD 与核心状态机后，再进入数据库设计。
