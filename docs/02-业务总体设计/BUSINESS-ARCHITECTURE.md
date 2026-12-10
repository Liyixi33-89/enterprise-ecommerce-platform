# **第二阶段：业务总体设计（Business Architecture）**

正式开始下一阶段。

本阶段不急着生成数据库 DDL，也不直接进入 Java 代码开发。先把整个电商平台的业务模式、核心业务边界、业务实体关系、交易规则和业务流程确定下来。

这是后续数据库设计、接口设计、Java 领域模型设计和 React 页面设计的共同依据。

结合前面已经确定的项目方向，本阶段沿用以下基线：

- 项目：大型电商交易与订单履约系统。
- 前端：React + TypeScript。
- 后端：Java 21 + Spring Boot 3。
- 初始架构：模块化单体，预留微服务拆分。
- 核心业务：商品、交易、订单、库存、支付、履约、售后、财务。
- 订单模型：父订单 + 商家子订单 + 履约单。
- 核心原则：Java 是交易数据的唯一权威，业务状态必须可追踪、可补偿、可审计。

本阶段交付文档：

正在建设

# **业务总体设计规范**

BUSINESS-ARCHITECTURE-001 · V1.0

| 交付内容    | 结果   |
| ------- | ---- |
| 业务定位与范围 | 明确   |
| 用户及组织角色 | 明确   |
| 业务领域划分  | 明确   |
| 核心业务实体  | 明确   |
| 订单业务模型  | 初步确定 |
| 交易生命周期  | 初步确定 |
| 库存业务规则  | 初步确定 |
| 支付业务规则  | 初步确定 |
| 业务决策清单  | 待冻结  |

# **一、项目业务定位**

## **1.1 平台定位**

建设一套支持平台自营、第三方商家经营、统一交易管理和多仓库履约的综合电商平台。

这里将平台设计为具有扩展能力的多商家电商架构，但自营与第三方商家的具体经营模式仍需要正式确认。

平台具备以下能力：

1. 平台统一商品管理。
2. 多商家入驻与经营。
3. 多 SKU 商品销售。
4. 统一购物车和订单结算。
5. 统一营销和价格计算。
6. 统一订单交易管理。
7. 多仓库库存管理。
8. 多渠道支付。
9. 多商家订单拆分。
10. 多包裹物流履约。
11. 统一售后和退款。
12. 商家资金结算。

## **1.2 业务参与主体**

\#chatgpt-mermaid-\_r_afd\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(45, 45, 43);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_afd\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_afd\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_afd\_ .error-icon{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-\_r_afd\_ .error-text{fill:rgb(45, 45, 43);stroke:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afd\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_afd\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_afd\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_afd\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_afd\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_afd\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_afd\_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_afd\_ .marker.cross{stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_afd\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_afd\_ p{margin:0;}#chatgpt-mermaid-\_r_afd\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afd\_ .cluster-label text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afd\_ .cluster-label span{color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afd\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_afd\_ .label text,#chatgpt-mermaid-\_r_afd\_ span{fill:rgb(45, 45, 43);color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afd\_ .node rect,#chatgpt-mermaid-\_r_afd\_ .node circle,#chatgpt-mermaid-\_r_afd\_ .node ellipse,#chatgpt-mermaid-\_r_afd\_ .node polygon,#chatgpt-mermaid-\_r_afd\_ .node path{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-\_r_afd\_ .rough-node .label text,#chatgpt-mermaid-\_r_afd\_ .node .label text,#chatgpt-mermaid-\_r_afd\_ .image-shape .label,#chatgpt-mermaid-\_r_afd\_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-\_r_afd\_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-\_r_afd\_ .rough-node .label,#chatgpt-mermaid-\_r_afd\_ .node .label,#chatgpt-mermaid-\_r_afd\_ .image-shape .label,#chatgpt-mermaid-\_r_afd\_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-\_r_afd\_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_afd\_ .root .anchor path{fill:rgba(45, 45, 43, 0.494)!important;stroke-width:0;stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_afd\_ .arrowheadPath{fill:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_afd\_ .edgePath .path{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;}#chatgpt-mermaid-\_r_afd\_ .flowchart-link{stroke:rgba(45, 45, 43, 0.494);fill:none;}#chatgpt-mermaid-\_r_afd\_ .edgeLabel{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-\_r_afd\_ .edgeLabel p{background-color:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_afd\_ .edgeLabel rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_afd\_ .labelBkg{background-color:rgba(249, 249, 247, 0.5);}#chatgpt-mermaid-\_r_afd\_ .cluster rect{fill:rgba(250, 250, 248, 0.96);stroke:rgba(45, 45, 43, 0.08);stroke-width:1px;}#chatgpt-mermaid-\_r_afd\_ .cluster text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afd\_ .cluster span{color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afd\_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgba(250, 250, 248, 0.96);border:1px solid rgba(45, 45, 43, 0.08);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-\_r_afd\_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afd\_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-\_r_afd\_ .icon-shape,#chatgpt-mermaid-\_r_afd\_ .image-shape{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-\_r_afd\_ .icon-shape p,#chatgpt-mermaid-\_r_afd\_ .image-shape p{background-color:rgb(249, 249, 247);padding:2px;}#chatgpt-mermaid-\_r_afd\_ .icon-shape .label rect,#chatgpt-mermaid-\_r_afd\_ .image-shape .label rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_afd\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_afd\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_afd\_ .node .neo-node{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-\_r_afd\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_afd\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_afd\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_afd\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_afd\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_afd\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_afd\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_afd\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_afd\_ [data-look="neo"].node .neo-line path{stroke:rgb(79, 141, 247);filter:none;}#chatgpt-mermaid-\_r_afd\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_afd\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_afd\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_afd\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_afd\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_afd\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_afd\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_afd\_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(204, 125, 94);}#chatgpt-mermaid-\_r_afd\_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(204, 125, 94);}#chatgpt-mermaid-\_r_afd\_ .node tspan[font-weight="normal"],#chatgpt-mermaid-\_r_afd\_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-\_r_afd\_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(249, 249, 247);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-\_r_afd\_ .node rect,#chatgpt-mermaid-\_r_afd\_ .node circle,#chatgpt-mermaid-\_r_afd\_ .node ellipse,#chatgpt-mermaid-\_r_afd\_ .node polygon,#chatgpt-mermaid-\_r_afd\_ .node path{fill:rgb(243, 233, 227);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_afd\_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-\_r_afd\_ .mermaid-decision .label-container{fill:rgb(249, 249, 247);stroke:rgb(79, 141, 247);stroke-dasharray:2,2;}#chatgpt-mermaid-\_r_afd\_ .edgePaths .flowchart-link{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-\_r_afd\_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_afd\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}电商平台消费者平台运营入驻商家仓储组织物流服务商支付服务商财务组织商品购买订单支付售后申请商品审核交易监管商品经营订单处理库存管理仓库出库物流配送资金支付对账结算

# **二、业务领域划分**

## **2.1 领域模块总览**

系统按照业务职责划分为以下领域。

| 一级领域 | 二级业务模块        | 核心职责    |
| ---- | ------------- | ------- |
| 用户域  | 用户、账户、地址      | 用户身份及资料 |
| 商家域  | 商家、店铺、入驻      | 商家经营主体  |
| 商品域  | SPU、SKU、类目、品牌 | 商品管理    |
| 搜索域  | 搜索、索引、推荐      | 商品检索    |
| 购物域  | 购物车、收藏        | 购买意向    |
| 定价域  | 商品定价、计价、运费    | 交易价格    |
| 营销域  | 优惠券、满减、活动     | 促销优惠    |
| 交易域  | 结算、下单、订单拆分    | 交易创建    |
| 订单域  | 父订单、子订单、订单明细  | 订单生命周期  |
| 库存域  | 库存、预占、流水      | 库存管理    |
| 支付域  | 支付单、支付流水、退款   | 资金交易    |
| 仓储域  | 仓库、库位、拣货、出库   | 仓储作业    |
| 履约域  | 履约任务、包裹、发货    | 订单交付    |
| 物流域  | 运单、物流轨迹       | 配送管理    |
| 售后域  | 退款、退货、换货      | 售后服务    |
| 财务域  | 对账、商家结算、资金流水  | 财务管理    |
| 平台域  | 角色、权限、运营、审计   | 平台治理    |

## **2.2 领域边界原则**

必须遵守以下约束：

- 商品域负责商品信息，不负责库存扣减。
- 价格域负责计价，不负责订单创建。
- 交易域负责组织下单流程，不直接拥有库存数据。
- 订单域负责订单状态，不负责支付渠道交互。
- 库存域负责库存变更，不允许其他模块直接修改库存表。
- 支付域负责支付结果，不允许订单域伪造支付成功。
- 履约域负责发货任务，不直接修改支付流水。
- 售后域负责售后流程，不允许绕过支付域直接修改退款结果。
- 财务域负责账务核对，不以订单状态代替资金事实。

这些边界在后续 Java 模块设计中必须落实为接口和数据访问约束。

# **三、核心业务组织模型**

## **3.1 平台组织关系**

平台需要支持：

```
平台
├── 平台运营组织
├── 平台财务组织
├── 商家组织
│   ├── 商家 A
│   │   ├── 店铺 A1
│   │   └── 店铺 A2
│   └── 商家 B
│       └── 店铺 B1
├── 仓储组织
│   ├── 仓库 X
│   └── 仓库 Y
└── 物流服务商
```

需要特别区分：

- 商家：经营主体。
- 店铺：销售主体。
- 仓库：库存及实物管理主体。
- 履约单：实际交付任务。
- 物流公司：商品配送服务主体。

不能把商家、店铺、仓库设计成同一个实体。

## **3.2 多商家经营规则**

建议：

1. 平台可以自营商品。
2. 商家可以独立经营商品。
3. 一个商家可以拥有多个店铺。
4. 一个店铺可以销售多个 SPU。
5. 一个 SKU 可以配置多个销售渠道或销售价格，但必须明确库存归属和销售范围。
6. 平台可以对商家商品进行审核。
7. 商家只能管理授权范围内的数据。
8. 平台拥有监管权限。

# **四、核心订单业务模型**

这是本阶段最重要的设计之一。

## **4.1 订单层级**

采用三级业务结构：

\#chatgpt-mermaid-\_r_afo\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(45, 45, 43);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_afo\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_afo\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_afo\_ .error-icon{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-\_r_afo\_ .error-text{fill:rgb(45, 45, 43);stroke:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afo\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_afo\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_afo\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_afo\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_afo\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_afo\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_afo\_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_afo\_ .marker.cross{stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_afo\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_afo\_ p{margin:0;}#chatgpt-mermaid-\_r_afo\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afo\_ .cluster-label text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afo\_ .cluster-label span{color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afo\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_afo\_ .label text,#chatgpt-mermaid-\_r_afo\_ span{fill:rgb(45, 45, 43);color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afo\_ .node rect,#chatgpt-mermaid-\_r_afo\_ .node circle,#chatgpt-mermaid-\_r_afo\_ .node ellipse,#chatgpt-mermaid-\_r_afo\_ .node polygon,#chatgpt-mermaid-\_r_afo\_ .node path{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-\_r_afo\_ .rough-node .label text,#chatgpt-mermaid-\_r_afo\_ .node .label text,#chatgpt-mermaid-\_r_afo\_ .image-shape .label,#chatgpt-mermaid-\_r_afo\_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-\_r_afo\_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-\_r_afo\_ .rough-node .label,#chatgpt-mermaid-\_r_afo\_ .node .label,#chatgpt-mermaid-\_r_afo\_ .image-shape .label,#chatgpt-mermaid-\_r_afo\_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-\_r_afo\_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_afo\_ .root .anchor path{fill:rgba(45, 45, 43, 0.494)!important;stroke-width:0;stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_afo\_ .arrowheadPath{fill:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_afo\_ .edgePath .path{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;}#chatgpt-mermaid-\_r_afo\_ .flowchart-link{stroke:rgba(45, 45, 43, 0.494);fill:none;}#chatgpt-mermaid-\_r_afo\_ .edgeLabel{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-\_r_afo\_ .edgeLabel p{background-color:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_afo\_ .edgeLabel rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_afo\_ .labelBkg{background-color:rgba(249, 249, 247, 0.5);}#chatgpt-mermaid-\_r_afo\_ .cluster rect{fill:rgba(250, 250, 248, 0.96);stroke:rgba(45, 45, 43, 0.08);stroke-width:1px;}#chatgpt-mermaid-\_r_afo\_ .cluster text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afo\_ .cluster span{color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afo\_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgba(250, 250, 248, 0.96);border:1px solid rgba(45, 45, 43, 0.08);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-\_r_afo\_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_afo\_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-\_r_afo\_ .icon-shape,#chatgpt-mermaid-\_r_afo\_ .image-shape{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-\_r_afo\_ .icon-shape p,#chatgpt-mermaid-\_r_afo\_ .image-shape p{background-color:rgb(249, 249, 247);padding:2px;}#chatgpt-mermaid-\_r_afo\_ .icon-shape .label rect,#chatgpt-mermaid-\_r_afo\_ .image-shape .label rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_afo\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_afo\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_afo\_ .node .neo-node{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-\_r_afo\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_afo\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_afo\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_afo\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_afo\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_afo\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_afo\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_afo\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_afo\_ [data-look="neo"].node .neo-line path{stroke:rgb(79, 141, 247);filter:none;}#chatgpt-mermaid-\_r_afo\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_afo\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_afo\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_afo\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_afo\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_afo\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_afo\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_afo\_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(204, 125, 94);}#chatgpt-mermaid-\_r_afo\_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(204, 125, 94);}#chatgpt-mermaid-\_r_afo\_ .node tspan[font-weight="normal"],#chatgpt-mermaid-\_r_afo\_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-\_r_afo\_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(249, 249, 247);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-\_r_afo\_ .node rect,#chatgpt-mermaid-\_r_afo\_ .node circle,#chatgpt-mermaid-\_r_afo\_ .node ellipse,#chatgpt-mermaid-\_r_afo\_ .node polygon,#chatgpt-mermaid-\_r_afo\_ .node path{fill:rgb(243, 233, 227);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_afo\_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-\_r_afo\_ .mermaid-decision .label-container{fill:rgb(249, 249, 247);stroke:rgb(79, 141, 247);stroke-dasharray:2,2;}#chatgpt-mermaid-\_r_afo\_ .edgePaths .flowchart-link{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-\_r_afo\_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_afo\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}用户提交一次购买请求交易单 Trade父订单 Parent Order商家子订单 A商家子订单 B订单明细订单明细履约单履约单仓库 X仓库 Y

三者职责：

| 实体   | 职责       | 说明           |
| ---- | -------- | ------------ |
| 交易单  | 表示一次交易提交 | 处理请求幂等和交易过程  |
| 父订单  | 消费者订单视角  | 统一展示一次购买     |
| 子订单  | 商家交易视角   | 商家独立处理       |
| 订单明细 | 商品购买明细   | 记录 SKU 和价格快照 |
| 履约单  | 仓库交付视角   | 组织拣货、打包、发货   |

这里需要注意：交易单不一定等于父订单。交易请求可能失败，也可能经过重试；父订单则代表已经成功建立的业务订单。

## **4.2 父订单规则**

父订单负责：

- 用户购买记录。
- 订单总金额。
- 用户支付金额。
- 统一订单展示。
- 子订单汇总状态。
- 用户取消入口。
- 统一订单查询。

父订单不直接承担仓库拣货和实际库存扣减职责。

## **4.3 子订单规则**

每个子订单对应一个商家交易单元。

负责：

- 商家订单处理。
- 商家商品明细。
- 商家应收金额计算。
- 商家发货管理。
- 商家售后处理。
- 商家经营数据统计。

## **4.4 履约单规则**

履约单根据仓库分配和履约策略生成。

支持：

- 一个子订单对应一个履约单。
- 一个子订单对应多个履约单。
- 一个履约单包含多个订单明细。
- 一个订单明细拆分到多个履约单。
- 一个履约单产生多个包裹。

最后两种能力是否在首期开放，需要在履约规则中进一步确认。

# **五、交易生命周期设计**

## **5.1 核心交易流程**

支付中心订单中心库存中心价格中心交易中心用户支付中心订单中心库存中心价格中心交易中心用户\#chatgpt-mermaid-\_r_aga\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(45, 45, 43);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_aga\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_aga\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_aga\_ .error-icon{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-\_r_aga\_ .error-text{fill:rgb(45, 45, 43);stroke:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aga\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_aga\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_aga\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_aga\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_aga\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_aga\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_aga\_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_aga\_ .marker.cross{stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_aga\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_aga\_ p{margin:0;}#chatgpt-mermaid-\_r_aga\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aga\_ .cluster-label text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aga\_ .cluster-label span{color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aga\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_aga\_ .label text,#chatgpt-mermaid-\_r_aga\_ span{fill:rgb(45, 45, 43);color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aga\_ .node rect,#chatgpt-mermaid-\_r_aga\_ .node circle,#chatgpt-mermaid-\_r_aga\_ .node ellipse,#chatgpt-mermaid-\_r_aga\_ .node polygon,#chatgpt-mermaid-\_r_aga\_ .node path{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-\_r_aga\_ .rough-node .label text,#chatgpt-mermaid-\_r_aga\_ .node .label text,#chatgpt-mermaid-\_r_aga\_ .image-shape .label,#chatgpt-mermaid-\_r_aga\_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-\_r_aga\_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-\_r_aga\_ .rough-node .label,#chatgpt-mermaid-\_r_aga\_ .node .label,#chatgpt-mermaid-\_r_aga\_ .image-shape .label,#chatgpt-mermaid-\_r_aga\_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-\_r_aga\_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_aga\_ .root .anchor path{fill:rgba(45, 45, 43, 0.494)!important;stroke-width:0;stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_aga\_ .arrowheadPath{fill:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_aga\_ .edgePath .path{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;}#chatgpt-mermaid-\_r_aga\_ .flowchart-link{stroke:rgba(45, 45, 43, 0.494);fill:none;}#chatgpt-mermaid-\_r_aga\_ .edgeLabel{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-\_r_aga\_ .edgeLabel p{background-color:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_aga\_ .edgeLabel rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_aga\_ .labelBkg{background-color:rgba(249, 249, 247, 0.5);}#chatgpt-mermaid-\_r_aga\_ .cluster rect{fill:rgba(250, 250, 248, 0.96);stroke:rgba(45, 45, 43, 0.08);stroke-width:1px;}#chatgpt-mermaid-\_r_aga\_ .cluster text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aga\_ .cluster span{color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aga\_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgba(250, 250, 248, 0.96);border:1px solid rgba(45, 45, 43, 0.08);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-\_r_aga\_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_aga\_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-\_r_aga\_ .icon-shape,#chatgpt-mermaid-\_r_aga\_ .image-shape{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-\_r_aga\_ .icon-shape p,#chatgpt-mermaid-\_r_aga\_ .image-shape p{background-color:rgb(249, 249, 247);padding:2px;}#chatgpt-mermaid-\_r_aga\_ .icon-shape .label rect,#chatgpt-mermaid-\_r_aga\_ .image-shape .label rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_aga\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_aga\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_aga\_ .node .neo-node{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_aga\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_aga\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].node .neo-line path{stroke:rgb(79, 141, 247);filter:none;}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_aga\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_aga\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_aga\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aga\_ .actor{stroke:rgb(79, 141, 247);fill:rgb(243, 233, 227);stroke-width:1;}#chatgpt-mermaid-\_r_aga\_ rect.actor.outer-path[data-look="neo"]{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aga\_ rect.note[data-look="neo"]{stroke:rgb(204, 125, 94);fill:rgba(250, 250, 248, 0.96);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aga\_ text.actor>tspan{fill:rgb(45, 45, 43);stroke:none;}#chatgpt-mermaid-\_r_aga\_ .actor-line{stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_aga\_ .innerArc{stroke-width:1.5;stroke-dasharray:none;}#chatgpt-mermaid-\_r_aga\_ .messageLine0{stroke-width:1.5;stroke-dasharray:none;stroke:rgb(116, 116, 114);}#chatgpt-mermaid-\_r_aga\_ .messageLine1{stroke-width:1.5;stroke-dasharray:2,2;stroke:rgb(116, 116, 114);}#chatgpt-mermaid-\_r_aga\_ [id$="-arrowhead"] path{fill:rgb(116, 116, 114);stroke:rgb(116, 116, 114);}#chatgpt-mermaid-\_r_aga\_ .sequenceNumber{fill:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_aga\_ [id$="-sequencenumber"]{fill:rgb(116, 116, 114);}#chatgpt-mermaid-\_r_aga\_ [id$="-crosshead"] path{fill:rgb(116, 116, 114);stroke:rgb(116, 116, 114);}#chatgpt-mermaid-\_r_aga\_ .messageText{fill:rgb(45, 45, 43);stroke:none;}#chatgpt-mermaid-\_r_aga\_ .labelBox{stroke:rgba(45, 45, 43, 0.08);fill:rgb(249, 249, 247);filter:none;}#chatgpt-mermaid-\_r_aga\_ .labelText,#chatgpt-mermaid-\_r_aga\_ .labelText>tspan{fill:rgb(45, 45, 43);stroke:none;}#chatgpt-mermaid-\_r_aga\_ .loopText,#chatgpt-mermaid-\_r_aga\_ .loopText>tspan{fill:rgb(45, 45, 43);stroke:none;}#chatgpt-mermaid-\_r_aga\_ .sectionTitle,#chatgpt-mermaid-\_r_aga\_ .sectionTitle>tspan{fill:rgb(45, 45, 43);stroke:none;}#chatgpt-mermaid-\_r_aga\_ .loopLine{stroke-width:2px;stroke-dasharray:2,2;stroke:rgba(45, 45, 43, 0.08);fill:rgba(45, 45, 43, 0.08);}#chatgpt-mermaid-\_r_aga\_ .note{stroke:rgb(204, 125, 94);fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-\_r_aga\_ .noteText,#chatgpt-mermaid-\_r_aga\_ .noteText>tspan{fill:rgb(45, 45, 43);stroke:none;font-weight:normal;}#chatgpt-mermaid-\_r_aga\_ .activation0{fill:rgba(250, 250, 248, 0.96);stroke:hsla(60, 16.6666666667%, 87.6470588235%, 0.96);}#chatgpt-mermaid-\_r_aga\_ .activation1{fill:rgba(250, 250, 248, 0.96);stroke:hsla(60, 16.6666666667%, 87.6470588235%, 0.96);}#chatgpt-mermaid-\_r_aga\_ .activation2{fill:rgba(250, 250, 248, 0.96);stroke:hsla(60, 16.6666666667%, 87.6470588235%, 0.96);}#chatgpt-mermaid-\_r_aga\_ .actorPopupMenu{position:absolute;}#chatgpt-mermaid-\_r_aga\_ .actorPopupMenuPanel{position:absolute;fill:rgb(243, 233, 227);box-shadow:0px 8px 16px 0px rgba(0,0,0,0.2);filter:drop-shadow(3px 5px 2px rgb(0 0 0 / 0.4));}#chatgpt-mermaid-\_r_aga\_ .actor-man circle,#chatgpt-mermaid-\_r_aga\_ line{fill:rgb(243, 233, 227);stroke-width:2px;}#chatgpt-mermaid-\_r_aga\_ g rect.rect{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));stroke:rgb(79, 141, 247);}#chatgpt-mermaid-\_r_aga\_ .node .neo-node{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_aga\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_aga\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].node .neo-line path{stroke:rgb(79, 141, 247);filter:none;}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_aga\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_aga\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aga\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_aga\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_aga\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}提交订单请求计算订单金额返回计价结果请求库存预占返回预占结果创建父订单和子订单返回订单信息创建支付单返回支付信息返回下单结果发起支付通知支付成功更新订单状态

## **5.2 交易必须满足的规则**

1. 交易提交前重新计算金额。
2. 交易提交时校验商品销售状态。
3. 交易提交时校验 SKU。
4. 库存预占必须成功。
5. 父订单和子订单必须具有一致的业务关联。
6. 支付单必须关联明确的订单支付范围。
7. 重复提交不能重复创建订单。
8. 交易失败必须执行必要的资源补偿。

## **5.3 支付模型建议**

建议采用：

**父订单统一支付，子订单分别分摊。**

例如：

| 子订单  | 金额    |
| ---- | ----- |
| 商家 A | 300 元 |
| 商家 B | 200 元 |
| 父订单  | 500 元 |

用户支付 500 元，支付中心创建一笔父订单支付单，系统保留各子订单的应付金额、优惠分摊、运费分摊和结算金额。

退款时必须按子订单及订单明细核算可退金额。

这里需要区分支付金额、商家应结金额和平台佣金，不能直接认为子订单金额就是商家最终收入。

# **六、库存业务总体设计**

## **6.1 库存模型**

采用多仓库、多 SKU 库存模型。

核心实体：

- SKU。
- 仓库。
- 仓库库存。
- 库存预占记录。
- 库存变更流水。
- 库存调整单。

库存按仓库和 SKU 维度管理。

库存账本字段（销售库存账本，库存中心权威维护）：

| 字段 | 含义 |
| --- | --- |
| total_stock | 仓内实物在库数量，含未支付预占与已支付待出库；支付确认不减 |
| reserved_stock | 待支付预占数量 |
| allocated_stock | 已支付、尚未出库的履约占用 |
| locked_stock | 人工冻结、质检隔离、残次品等不可售数量 |
| sold_stock | 累计出库统计，不参与当前库存公式 |
| available_stock | 当前可售数量，计算字段，禁止业务接口独立写入 |
| version | 乐观锁版本 |

物理在库由仓储中心／WMS 独立账本维护，库存中心仅保留只读投影用于对账；**不得将销售库存账本字段解释为仓库实时物理在库数量**。

计算关系：

\\[ available = total - reserved - allocated - locked \\]

## **6.2 库存生命周期**

\#chatgpt-mermaid-\_r_agn\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(45, 45, 43);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_agn\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_agn\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_agn\_ .error-icon{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-\_r_agn\_ .error-text{fill:rgb(45, 45, 43);stroke:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_agn\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_agn\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_agn\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_agn\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_agn\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_agn\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_agn\_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_agn\_ .marker.cross{stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_agn\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_agn\_ p{margin:0;}#chatgpt-mermaid-\_r_agn\_ defs [id$="-barbEnd"]{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_agn\_ g.stateGroup text{fill:rgb(79, 141, 247);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_agn\_ g.stateGroup text{fill:rgb(45, 45, 43);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_agn\_ g.stateGroup .state-title{font-weight:bolder;fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_agn\_ g.stateGroup rect{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);}#chatgpt-mermaid-\_r_agn\_ g.stateGroup line{stroke:rgba(45, 45, 43, 0.494);stroke-width:1;}#chatgpt-mermaid-\_r_agn\_ .transition{stroke:rgba(45, 45, 43, 0.494);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_agn\_ .stateGroup .composit{fill:transparent;border-bottom:1px;}#chatgpt-mermaid-\_r_agn\_ .stateGroup .alt-composit{fill:#e0e0e0;border-bottom:1px;}#chatgpt-mermaid-\_r_agn\_ .state-note{stroke:rgb(204, 125, 94);fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-\_r_agn\_ .state-note text{fill:rgb(45, 45, 43);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_agn\_ .stateLabel .box{stroke:none;stroke-width:0;fill:rgb(243, 233, 227);opacity:0.5;}#chatgpt-mermaid-\_r_agn\_ .edgeLabel .label rect{fill:rgb(243, 233, 227);opacity:0.5;}#chatgpt-mermaid-\_r_agn\_ .edgeLabel{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-\_r_agn\_ .edgeLabel p{background-color:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_agn\_ .edgeLabel rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-\_r_agn\_ .edgeLabel .label text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_agn\_ .label div .edgeLabel{color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_agn\_ .stateLabel text{fill:rgb(45, 45, 43);font-size:10px;font-weight:bold;}#chatgpt-mermaid-\_r_agn\_ .node circle.state-start{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_agn\_ .node .fork-join{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_agn\_ .node circle.state-end{fill:rgb(79, 141, 247);stroke:transparent;stroke-width:1.5;}#chatgpt-mermaid-\_r_agn\_ .end-state-inner{fill:transparent;stroke-width:1.5;}#chatgpt-mermaid-\_r_agn\_ .node rect{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-\_r_agn\_ .node polygon{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-\_r_agn\_ [id$="-barbEnd"]{fill:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-\_r_agn\_ .statediagram-cluster rect{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-\_r_agn\_ .cluster-label,#chatgpt-mermaid-\_r_agn\_ .nodeLabel{color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_agn\_ .statediagram-cluster rect.outer{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_agn\_ .statediagram-state .divider{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-\_r_agn\_ .statediagram-state .title-state{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_agn\_ .statediagram-cluster.statediagram-cluster .inner{fill:transparent;}#chatgpt-mermaid-\_r_agn\_ .statediagram-cluster.statediagram-cluster-alt .inner{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-\_r_agn\_ .statediagram-cluster .inner{rx:0;ry:0;}#chatgpt-mermaid-\_r_agn\_ .statediagram-state rect.basic{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_agn\_ .statediagram-state rect.divider{stroke-dasharray:10,10;fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-\_r_agn\_ .note-edge{stroke-dasharray:5;}#chatgpt-mermaid-\_r_agn\_ .statediagram-note rect{fill:rgba(250, 250, 248, 0.96);stroke:rgb(204, 125, 94);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-\_r_agn\_ .statediagram-note rect{fill:rgba(250, 250, 248, 0.96);stroke:rgb(204, 125, 94);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-\_r_agn\_ .statediagram-note text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_agn\_ .statediagram-note .nodeLabel{color:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_agn\_ .statediagram .edgeLabel{color:red;}#chatgpt-mermaid-\_r_agn\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_agn\_ [id$="-dependencyEnd"]{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);stroke-width:1;}#chatgpt-mermaid-\_r_agn\_ .statediagramTitleText{text-anchor:middle;font-size:18px;fill:rgb(45, 45, 43);}#chatgpt-mermaid-\_r_agn\_ [data-look="neo"].statediagram-cluster rect{fill:rgb(243, 233, 227);stroke:url(#chatgpt-mermaid-\_r_agn\_-gradient);stroke-width:1;}#chatgpt-mermaid-\_r_agn\_ [data-look="neo"].statediagram-cluster rect.outer{rx:5px;ry:5px;filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_agn\_ .node .neo-node{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-\_r_agn\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_agn\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_agn\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_agn\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_agn\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_agn\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_agn\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_agn\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_agn\_ [data-look="neo"].node .neo-line path{stroke:rgb(79, 141, 247);filter:none;}#chatgpt-mermaid-\_r_agn\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_agn\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_agn\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_agn\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_agn\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_agn\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_agn\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_agn\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}AVAILABLERESERVEDDEDUCTEDRELEASED订单预占支付成功确认订单取消恢复可售

库存操作必须有业务流水。

| 操作 | total | reserved | allocated | locked | sold | 可售 available | 物理账本 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 初始入库 100 | +100 | 0 | 0 | 0 | 0 | +100 | +100 |
| 下单预占 2 | 0 | +2 | 0 | 0 | 0 | -2 | 不变 |
| 支付确认 2 | 0 | -2 | +2 | 0 | 0 | 0（不回补） | 不变 |
| 仓库拣货锁定 | 0 | 0 | 0 | 0 | 0 | 0 | 物理锁定 +2 |
| 仓库实际出库 2 | -2 | 0 | -2 | 0 | +2 | 0 | -2 |
| 取消未支付订单释放 2 | 0 | -2 | 0 | 0 | 0 | +2 | 不变 |

> **禁止双扣**：支付确认只做 `reserved→allocated`，`total` 不变；仓库出库才 `total -q`，`total` 全程只减一次。

注意：支付成功后的库存确认扣减只是销售库存账务变化，并不代表商品已经物理出库。真正的仓库实物出库应在履约出库环节记录，两个动作不能混为一谈。

## **6.3 库存业务规则**

- 一个 SKU 可以存在于多个仓库。
- 每个仓库独立管理库存。
- 下单前需要计算可售库存。
- 下单后执行库存预占。
- 支付成功后确认销售库存扣减。
- 订单取消时释放有效预占。
- 发货出库时记录仓库实物库存变化。
- 库存流水不能直接修改或删除。
- 所有库存变更必须幂等。
- 库存预占必须有有效期。

**修订记录（2026-12-10，依据 `INVENTORY-DOC-SYNC-001`）**：

- 修订前字段：`on_hand_qty`（释义“实物库存”）、`reserved_qty`、`unavailable_qty`、`available_qty`；公式 `available = onHand - reserved - unavailable`；生命周期表示例为“确认扣减 2 → 可售 0、预占 -2、实物 -2”。
- 修订后：字段改为 `total/reserved/allocated/locked/sold/available`，公式 `available = total - reserved - allocated - locked`；支付确认不减 `total`，出库才减 `total`，物理账本独立维护。
- 修订原因：旧口径把销售账本数量等同于物理库存且缺少 `allocated`，会造成已售商品重新可售与出库重复扣减，违反 AGENTS.md 第 35 行“禁止双扣”基线。

## **6.4 库存异常场景**

| 场景          | 处理策略     |
| ----------- | -------- |
| 预占成功、订单创建失败 | 释放预占     |
| 订单创建成功、支付超时 | 释放预占     |
| 支付成功、库存确认失败 | 重试及补偿    |
| 订单取消与支付成功并发 | 状态条件竞争处理 |
| 重复释放        | 幂等拒绝     |
| 重复扣减        | 幂等拒绝     |
| 仓库实际库存不足    | 进入异常处理   |

特别强调：库存预占、支付成功、订单取消需要有统一的业务协调机制，不能由三个定时任务各自独立修改状态。

# **七、支付与资金业务设计**

## **7.1 支付业务实体**

建议区分：

| 实体     | 业务职责        |
| ------ | ----------- |
| 支付单    | 用户支付请求      |
| 支付流水   | 渠道实际交易记录    |
| 支付回调记录 | 渠道通知留痕      |
| 退款单    | 退款业务申请      |
| 退款流水   | 实际退款渠道记录    |
| 资金分摊记录 | 父订单与子订单资金分配 |

## **7.2 支付生命周期**

```
订单创建
   ↓
支付单创建
   ↓
等待用户支付
   ↓
渠道支付处理中
   ↓
渠道支付成功
   ↓
本地支付确认
   ↓
订单支付状态更新
   ↓
触发库存确认和履约
```

必须区分：

- 用户发起支付。
- 渠道受理支付。
- 渠道支付成功。
- 本地系统确认支付成功。

这四个概念不是同一件事。

## **7.3 支付一致性规则**

1. 一个支付请求必须有唯一业务编号。
2. 支付单金额不可被客户端修改。
3. 支付回调必须验证签名。
4. 回调金额必须校验。
5. 回调必须验证商户订单号。
6. 重复回调不能重复入账。
7. 渠道支付成功但本地处理失败时必须能够恢复。
8. 订单关闭与支付成功并发时必须进入明确的异常处理流程。
9. 退款金额不能超过可退金额。
10. 支付流水必须永久保留必要的财务审计记录。

## **7.4 退款模型**

例如父订单 500 元：

- 商家 A：300 元。
- 商家 B：200 元。

用户对商家 A 的商品申请退款 100 元。

系统应该：

1. 创建售后单。
2. 关联商家 A 的子订单。
3. 关联对应订单明细。
4. 计算可退金额。
5. 创建退款单。
6. 调用支付渠道。
7. 获取退款结果。
8. 更新退款流水。
9. 更新订单退款汇总。
10. 更新商家结算数据。

不能因为子订单退款 100 元，就直接把父订单状态改成全部退款。

# **八、仓储与履约业务设计**

## **8.1 履约业务模型**

建议建立以下层级：

```
订单
  └── 子订单
       └── 履约单
            ├── 拣货单
            ├── 包裹
            │    └── 运单
            └── 出库记录
```

各对象职责：

| 对象   | 职责       |
| ---- | -------- |
| 子订单  | 商家交易责任   |
| 履约单  | 仓库执行任务   |
| 拣货单  | 仓库拣货任务   |
| 包裹   | 实际发货商品集合 |
| 运单   | 物流配送凭证   |
| 出库记录 | 实际库存出库凭证 |

## **8.2 仓库分配策略**

建议预留以下分配策略：

1. 就近仓库。
2. 库存充足优先。
3. 物流成本优先。
4. 仓库负载均衡。
5. 指定仓库。
6. 商家指定仓库。

仓库分配时需要考虑：

- 商品库存。
- 仓库配送范围。
- 仓库服务能力。
- 物流时效。
- 仓库营业状态。
- 商品特殊存储要求。

## **8.3 部分发货**

例如一个子订单有三个 SKU：

| SKU   | 数量 | 发货情况 |
| ----- | -- | ---- |
| SKU-A | 2  | 已发货  |
| SKU-B | 1  | 已发货  |
| SKU-C | 3  | 未发货  |

子订单此时应该处于部分发货状态，而不是已完成发货。

必须以订单明细的实际履约数量计算发货进度。

# **九、售后业务总体设计**

## **9.1 售后业务与订单业务分离**

订单状态反映交易和履约进度。

售后状态反映退款、退货和换货进度。

二者必须独立。

例如：

```
订单状态：已完成
售后状态：退款处理中
```

这是合法的业务状态组合。

## **9.2 售后实体关系**

```
父订单
  └── 子订单
       └── 订单明细
            └── 售后单
                 ├── 售后明细
                 ├── 退货物流
                 ├── 审核记录
                 └── 退款单
```

## **9.3 售后业务约束**

- 申请数量不得超过可售后数量。
- 累计退款金额不得超过实际可退金额。
- 已退款商品不能再次重复退款。
- 售后申请必须关联订单明细。
- 退款必须经过支付中心。
- 退货入库必须经过仓储库存流程。
- 换货需要建立新的履约任务。
- 售后操作必须保留操作记录。

# **十、业务数据权限设计**

大型电商涉及平台、商家、仓库、财务等多种角色。

建议采用：

**RBAC + 数据范围权限 + 业务归属校验。**

| 角色      | 数据访问范围    |
| ------- | --------- |
| 平台超级管理员 | 全平台       |
| 平台运营    | 授权业务范围    |
| 商家管理员   | 本商家及授权店铺  |
| 店铺运营    | 指定店铺      |
| 仓库管理员   | 指定仓库      |
| 仓库操作员   | 授权仓库作业    |
| 财务人员    | 授权财务数据    |
| 客服人员    | 授权订单及售后数据 |
| 消费者     | 本人数据      |

特别注意：

商家查询订单时，不能仅依靠前端传入 merchantId。

后端必须从当前登录身份和授权关系中取得商家范围，再执行数据过滤。

# **十一、核心业务事件设计**

为后续 RocketMQ 和 Outbox 设计建立统一事件体系。

| 事件编号    | 事件名称    | 生产领域 | 消费领域     |
| ------- | ------- | ---- | -------- |
| EVT-001 | 订单创建成功  | 订单   | 库存、营销    |
| EVT-002 | 库存预占成功  | 库存   | 交易       |
| EVT-003 | 订单支付成功  | 支付   | 订单、库存    |
| EVT-004 | 订单取消成功  | 订单   | 库存、营销    |
| EVT-005 | 库存扣减成功  | 库存   | 履约       |
| EVT-006 | 履约单创建成功 | 履约   | 仓储       |
| EVT-007 | 商品出库成功  | 仓储   | 库存、履约    |
| EVT-008 | 物流发货成功  | 物流   | 订单、履约    |
| EVT-009 | 订单签收成功  | 物流   | 订单       |
| EVT-010 | 售后申请成功  | 售后   | 订单、商家    |
| EVT-011 | 退款成功    | 支付   | 售后、订单、财务 |
| EVT-012 | 对账完成    | 财务   | 平台运营     |

事件统一规范：

```
eventId
eventType
eventVersion
aggregateId
aggregateType
occurredAt
traceId
payload
```

每个消费者必须具备：

- 消息幂等。
- 消息失败重试。
- 消费状态记录。
- 异常消息处理。
- 必要的业务补偿。

另外，事件代表已经发生的事实，不能把一个尚未成功的操作提前发布成成功事件。

# **十二、正式业务决策清单**

现在需要把尚未确定的业务问题从总体设计中分离出来，避免后续开发人员自行推断。

建议建立 DEC-BIZ 决策记录。

| 编号          | 决策事项   | 当前建议            | 状态   |
| ----------- | ------ | --------------- | ---- |
| DEC-BIZ-001 | 平台经营模式 | 自营 + 第三方商家      | 待确认  |
| DEC-BIZ-002 | 订单层级   | 交易单 + 父订单 + 子订单 | 建议确定 |
| DEC-BIZ-003 | 支付方式   | 父订单统一支付         | 待确认  |
| DEC-BIZ-004 | 库存模型   | 多仓库 + 预占库存      | 建议确定 |
| DEC-BIZ-005 | 库存扣减   | `CONFIRMED`（非 CLOSED）：支付确认 `reserved -q、allocated +q`，`total` 不变 | 已确认，阶段 E 已关闭 |
| DEC-BIZ-006 | 订单超时时间 | `CONFIRMED`（非 CLOSED）：首期默认 30 分钟为可配置值、不硬编码 | 已确认，阶段 E 已关闭 |
| DEC-BIZ-007 | 仓库分配   | 支持多种分配策略        | 建议确定 |
| DEC-BIZ-008 | 部分发货   | 支持              | 建议确定 |
| DEC-BIZ-009 | 部分退款   | 支持              | 建议确定 |
| DEC-BIZ-010 | 商家结算   | 独立结算体系          | 建议确定 |
| DEC-BIZ-011 | 多包裹发货  | 预留支持            | 待确认  |
| DEC-BIZ-012 | 平台自营库存 | 独立库存归属          | 待确认  |

建议将已确定的规则固化为正式决策，未确定的规则保留为 OPEN，不能在后续 DDL 中擅自固化。

# **十三、本阶段交付验收**

业务总体设计需要满足以下条件，才能进入下一阶段。

| 验收编号   | 验收要求            |
| ------ | --------------- |
| BA-001 | 业务参与主体明确        |
| BA-002 | 平台、商家、店铺、仓库关系明确 |
| BA-003 | 业务领域职责边界明确      |
| BA-004 | 交易单、父订单、子订单关系明确 |
| BA-005 | 履约单与订单关系明确      |
| BA-006 | 库存生命周期明确        |
| BA-007 | 支付及退款业务规则明确     |
| BA-008 | 部分发货和部分退款规则明确   |
| BA-009 | 核心业务事件明确        |
| BA-010 | 未确定事项形成决策清单     |

**当前状态：业务总体设计 V1.0 草案已完成，尚未正式冻结。**

## **十四、现在需要确定一个关键业务问题**

这个问题会直接影响商品、订单、库存、商家、支付、财务等多个领域的数据库设计。

DEC-BIZ-001 · P0




**模式 C：自营 + 第三方多商家（推荐）**

同时支持平台自营和第三方商家，具备多店铺、多仓库、商家结算能力。



