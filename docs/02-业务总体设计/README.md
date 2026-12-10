# 02-系统架构 文档包

版本：V1.1
生成日期：2026-12-10
文件数：7

## 文件清单
1. 总体架构设计.md
2. 前端架构设计.md
3. 后端架构设计.md
4. 领域模型设计.md
5. 模块边界设计.md
6. 消息架构设计.md
7. 部署架构设计.md

## 使用说明
本目录为基于当前已知项目基线重新生成的架构设计稿。文档状态均为设计基线/待评审，不代表架构评审通过、代码已实现或基础设施已部署。

## 当前纳入的已知基线
- 经营模式：平台自营 + 第三方多商家（DEC-BIZ-001，CONFIRMED）。
- 前端：React 19 + TypeScript。
- 核心后端：Java 21 + Spring Boot 3 + MyBatis-Plus。
- 数据与中间件：MySQL 8、Redis 7、RocketMQ、Elasticsearch。
- 运行：Docker + Kubernetes。
- 首期：模块化单体，保留按需拆分微服务的能力。
- 订单层级：交易单 → 父订单 → 经营主体子订单 → 履约单。
- 库存当前模型：total_stock、reserved_stock、allocated_stock、locked_stock；available_stock = total_stock - reserved_stock - allocated_stock - locked_stock。
- 支付确认：reserved_stock -= q、allocated_stock += q、total_stock 不变。
- 销售库存账本与仓储物理库存台账分离。
- 可靠消息：本地事务 + Outbox + RocketMQ + 消费幂等 + 补偿。
- AI 扩展：Python 服务承担 AI 能力；Java 仍是核心交易数据权威，Python 不得直接写核心交易表。

## 重要未决事项
- locked_stock 已由 DEC-INV-103/104 正式纳入库存账户与可售公式，作为独立于预占、已分配的不可售库存分类管理。
- 父订单支付/分账/退款策略、目标性能指标、SLO、RPO/RTO、监控与配置中心选型等仍待 ADR/专项评审。
- Spring Cloud Alibaba、Kafka、Prometheus/Grafana 等未被擅自认定为冻结技术选型。

## 版本与状态说明
- V1.1：根据截至 2026-12-10 的已知业务与技术基线重新生成。
- CONFIRMED 不等于 CLOSED；设计稿不等于实施完成或验收通过。
- 需要在项目仓库中替换原目录时，请先进行差异审查和版本管理。
