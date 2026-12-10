下面给出一份面向企业级项目落地的《大型电商交易与订单履约系统 PRD》。

这份 PRD 不按照普通商城 Demo 的思路设计，而是按照大型电商平台、真实业务闭环、企业级后端架构、可持续演进的全栈工程来设计。

技术路线明确为：
- 前端：React + TypeScript
- 后端：Java 21 + Spring Boot 3
- 数据库：MySQL 8
- 缓存：Redis 7
- 消息队列：RocketMQ
- 搜索：Elasticsearch
- ORM：MyBatis-Plus
- 部署：Docker + Kubernetes
- 初期架构：模块化单体，预留微服务拆分能力
需要特别强调：大型电商不等于一开始就拆成几十个微服务。先把交易、库存、订单、支付、履约等领域的边界设计正确，再根据业务规模拆分。
项目正式规划稿
大型电商交易与订单履约系统
Product Requirements Document · PRD
项目类型

企业级全栈电商系统

文档版本

V1.0

前端技术

React + TypeScript

后端技术

Java + Spring Boot

核心领域

交易、订单、库存、履约

建设目标

企业级可演进系统



核心业务闭环

商品浏览 → 购物车 → 下单 → 支付 → 库存扣减 → 订单拆分 → 仓储发货 → 物流配送 → 确认收货 → 售后退款 → 财务对账

第一部分：项目概述
1. 项目背景
建设一套完整的大型电商交易与订单履约系统，实现从用户访问商品到订单最终履约完成的完整业务闭环。

系统需要支持：
1. 多用户并发访问。
2. 海量商品和 SKU 管理。
3. 高并发购物车和订单提交。
4. 库存预占、扣减、释放与防超卖。
5. 多种支付渠道接入。
6. 多商家、多仓库、多包裹订单履约。
7. 优惠券、满减、折扣等营销活动。
8. 退货、退款、换货等售后服务。
9. 财务对账与资金流水管理。
10. 运营管理、数据统计和业务监控。
2. 项目建设目标
目标	具体要求
业务完整性	覆盖电商交易全生命周期
高并发	支持高并发下单、支付和库存操作
数据一致性	保证订单、支付、库存数据一致
可扩展性	支持业务模块独立演进
高可用性	核心交易链路具备故障恢复能力
安全性	完善认证、授权、风控和数据保护
可观测性	日志、指标、链路追踪、告警
可维护性	清晰的领域边界、接口规范和工程规范

3. 项目范围
3.1 系统用户
用户类型	主要职责
普通消费者	浏览商品、购买商品、支付、售后
商家	商品管理、订单处理、发货、售后处理
平台运营	商品审核、活动管理、订单管理
仓库人员	库存管理、拣货、打包、出库
客服人员	订单查询、售后处理、客户服务
财务人员	支付流水、退款、对账
系统管理员	用户、角色、权限和系统配置

3.2 系统端划分
系统划分为四个主要业务端：
01. 用户商城端

React：面向消费者的商品购买和订单服务。
首页
商品搜索
商品详情
购物车
订单结算
支付
个人中心
售后




02. 平台运营管理端

React：平台商品、交易、营销、用户和财务管理。
商品管理
订单管理
用户管理
营销管理
库存管理
商家管理
财务管理
权限管理




03. 商家管理端

React：商家自主经营和订单履约。
店铺管理
商品发布
订单处理
发货管理
售后处理
经营统计




04. 仓储履约端

React：仓库作业和物流履约。
入库
库存
拣货
复核
打包
出库
物流交接



第二部分：业务总体架构
4. 核心业务模块
系统划分为 15 个业务模块。
编号	模块	核心职责	优先级
M01	用户中心	注册、登录、地址、账户	P0
M02	商品中心	SPU、SKU、类目、品牌	P0
M03	商品搜索	商品检索、筛选、排序	P1
M04	购物车	商品添加、修改、删除	P0
M05	价格中心	商品价格、活动价格、计价	P0
M06	营销中心	优惠券、满减、折扣	P1
M07	交易中心	订单试算、订单提交	P0
M08	订单中心	订单管理、状态流转	P0
M09	库存中心	库存预占、扣减、释放	P0
M10	支付中心	支付、退款、支付回调	P0
M11	仓储中心	仓库、拣货、打包、出库	P1
M12	物流中心	物流公司、运单、轨迹	P1
M13	售后中心	退款、退货、换货	P1
M14	财务中心	对账、结算、资金流水	P1
M15	平台管理中心	RBAC、运营管理、审计	P0

P0 是首期核心交易闭环必须交付的功能；P1 是完整商业运营能力的重要组成部分。
5. 系统业务流程
5.1 完整交易流程
#chatgpt-mermaid-_r_a8p_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(45, 45, 43);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_a8p_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_a8p_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_a8p_ .error-icon{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-_r_a8p_ .error-text{fill:rgb(45, 45, 43);stroke:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a8p_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_a8p_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_a8p_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_a8p_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_a8p_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_a8p_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_a8p_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a8p_ .marker.cross{stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a8p_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-_r_a8p_ p{margin:0;}#chatgpt-mermaid-_r_a8p_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a8p_ .cluster-label text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a8p_ .cluster-label span{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a8p_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_a8p_ .label text,#chatgpt-mermaid-_r_a8p_ span{fill:rgb(45, 45, 43);color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a8p_ .node rect,#chatgpt-mermaid-_r_a8p_ .node circle,#chatgpt-mermaid-_r_a8p_ .node ellipse,#chatgpt-mermaid-_r_a8p_ .node polygon,#chatgpt-mermaid-_r_a8p_ .node path{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_a8p_ .rough-node .label text,#chatgpt-mermaid-_r_a8p_ .node .label text,#chatgpt-mermaid-_r_a8p_ .image-shape .label,#chatgpt-mermaid-_r_a8p_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_a8p_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_a8p_ .rough-node .label,#chatgpt-mermaid-_r_a8p_ .node .label,#chatgpt-mermaid-_r_a8p_ .image-shape .label,#chatgpt-mermaid-_r_a8p_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_a8p_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_a8p_ .root .anchor path{fill:rgba(45, 45, 43, 0.494)!important;stroke-width:0;stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a8p_ .arrowheadPath{fill:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a8p_ .edgePath .path{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;}#chatgpt-mermaid-_r_a8p_ .flowchart-link{stroke:rgba(45, 45, 43, 0.494);fill:none;}#chatgpt-mermaid-_r_a8p_ .edgeLabel{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-_r_a8p_ .edgeLabel p{background-color:rgb(249, 249, 247);}#chatgpt-mermaid-_r_a8p_ .edgeLabel rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-_r_a8p_ .labelBkg{background-color:rgba(249, 249, 247, 0.5);}#chatgpt-mermaid-_r_a8p_ .cluster rect{fill:rgba(250, 250, 248, 0.96);stroke:rgba(45, 45, 43, 0.08);stroke-width:1px;}#chatgpt-mermaid-_r_a8p_ .cluster text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a8p_ .cluster span{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a8p_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgba(250, 250, 248, 0.96);border:1px solid rgba(45, 45, 43, 0.08);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_a8p_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a8p_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_a8p_ .icon-shape,#chatgpt-mermaid-_r_a8p_ .image-shape{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-_r_a8p_ .icon-shape p,#chatgpt-mermaid-_r_a8p_ .image-shape p{background-color:rgb(249, 249, 247);padding:2px;}#chatgpt-mermaid-_r_a8p_ .icon-shape .label rect,#chatgpt-mermaid-_r_a8p_ .image-shape .label rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-_r_a8p_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_a8p_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_a8p_ .node .neo-node{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-_r_a8p_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_a8p_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_a8p_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_a8p_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_a8p_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_a8p_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_a8p_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_a8p_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_a8p_ [data-look="neo"].node .neo-line path{stroke:rgb(79, 141, 247);filter:none;}#chatgpt-mermaid-_r_a8p_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_a8p_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_a8p_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_a8p_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_a8p_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_a8p_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_a8p_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_a8p_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(204, 125, 94);}#chatgpt-mermaid-_r_a8p_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(204, 125, 94);}#chatgpt-mermaid-_r_a8p_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_a8p_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_a8p_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(249, 249, 247);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_a8p_ .node rect,#chatgpt-mermaid-_r_a8p_ .node circle,#chatgpt-mermaid-_r_a8p_ .node ellipse,#chatgpt-mermaid-_r_a8p_ .node polygon,#chatgpt-mermaid-_r_a8p_ .node path{fill:rgb(243, 233, 227);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_a8p_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_a8p_ .mermaid-decision .label-container{fill:rgb(249, 249, 247);stroke:rgb(79, 141, 247);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_a8p_ .edgePaths .flowchart-link{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_a8p_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a8p_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}用户访问商城浏览商品选择商品 SKU加入购物车提交订单结算商品价格计算优惠券与营销计算库存可售校验提交订单库存预占生成订单创建支付单支付结果确认支付取消订单确认库存扣减订单拆分仓库拣货打包出库物流配送确认收货订单完成售后服务成功失败或超时




这里有一个重要的技术约束：

订单、支付和库存不能简单地依靠一次数据库事务完成全部操作。

需要通过状态机、幂等机制、可靠消息、事务补偿和定时任务保证最终一致性。
5.2 订单拆分流程
#chatgpt-mermaid-_r_a90_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(45, 45, 43);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_a90_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_a90_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_a90_ .error-icon{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-_r_a90_ .error-text{fill:rgb(45, 45, 43);stroke:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a90_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_a90_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_a90_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_a90_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_a90_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_a90_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_a90_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a90_ .marker.cross{stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a90_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-_r_a90_ p{margin:0;}#chatgpt-mermaid-_r_a90_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a90_ .cluster-label text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a90_ .cluster-label span{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a90_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_a90_ .label text,#chatgpt-mermaid-_r_a90_ span{fill:rgb(45, 45, 43);color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a90_ .node rect,#chatgpt-mermaid-_r_a90_ .node circle,#chatgpt-mermaid-_r_a90_ .node ellipse,#chatgpt-mermaid-_r_a90_ .node polygon,#chatgpt-mermaid-_r_a90_ .node path{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_a90_ .rough-node .label text,#chatgpt-mermaid-_r_a90_ .node .label text,#chatgpt-mermaid-_r_a90_ .image-shape .label,#chatgpt-mermaid-_r_a90_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_a90_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_a90_ .rough-node .label,#chatgpt-mermaid-_r_a90_ .node .label,#chatgpt-mermaid-_r_a90_ .image-shape .label,#chatgpt-mermaid-_r_a90_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_a90_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_a90_ .root .anchor path{fill:rgba(45, 45, 43, 0.494)!important;stroke-width:0;stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a90_ .arrowheadPath{fill:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a90_ .edgePath .path{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;}#chatgpt-mermaid-_r_a90_ .flowchart-link{stroke:rgba(45, 45, 43, 0.494);fill:none;}#chatgpt-mermaid-_r_a90_ .edgeLabel{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-_r_a90_ .edgeLabel p{background-color:rgb(249, 249, 247);}#chatgpt-mermaid-_r_a90_ .edgeLabel rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-_r_a90_ .labelBkg{background-color:rgba(249, 249, 247, 0.5);}#chatgpt-mermaid-_r_a90_ .cluster rect{fill:rgba(250, 250, 248, 0.96);stroke:rgba(45, 45, 43, 0.08);stroke-width:1px;}#chatgpt-mermaid-_r_a90_ .cluster text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a90_ .cluster span{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a90_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgba(250, 250, 248, 0.96);border:1px solid rgba(45, 45, 43, 0.08);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_a90_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a90_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_a90_ .icon-shape,#chatgpt-mermaid-_r_a90_ .image-shape{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-_r_a90_ .icon-shape p,#chatgpt-mermaid-_r_a90_ .image-shape p{background-color:rgb(249, 249, 247);padding:2px;}#chatgpt-mermaid-_r_a90_ .icon-shape .label rect,#chatgpt-mermaid-_r_a90_ .image-shape .label rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-_r_a90_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_a90_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_a90_ .node .neo-node{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-_r_a90_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_a90_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_a90_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_a90_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_a90_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_a90_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_a90_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_a90_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_a90_ [data-look="neo"].node .neo-line path{stroke:rgb(79, 141, 247);filter:none;}#chatgpt-mermaid-_r_a90_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_a90_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_a90_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_a90_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_a90_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_a90_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_a90_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_a90_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(204, 125, 94);}#chatgpt-mermaid-_r_a90_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(204, 125, 94);}#chatgpt-mermaid-_r_a90_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_a90_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_a90_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(249, 249, 247);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_a90_ .node rect,#chatgpt-mermaid-_r_a90_ .node circle,#chatgpt-mermaid-_r_a90_ .node ellipse,#chatgpt-mermaid-_r_a90_ .node polygon,#chatgpt-mermaid-_r_a90_ .node path{fill:rgb(243, 233, 227);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_a90_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_a90_ .mermaid-decision .label-container{fill:rgb(249, 249, 247);stroke:rgb(79, 141, 247);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_a90_ .edgePaths .flowchart-link{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_a90_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a90_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}用户订单父订单商家 A 子订单商家 B 子订单履约单 A1履约单 A2履约单 B1仓库 X仓库 Y




注意：订单拆分维度与实际仓储履约维度不是完全相同的。不能将商家订单直接等同于仓库出库单。

第三部分：功能需求详细设计
6. 用户中心
6.1 用户注册
功能要求：
- 手机号注册。
- 邮箱注册（可配置）。
- 验证码验证。
- 密码加密存储。
- 用户协议和隐私政策确认。
- 防止重复注册。
- 注册风控。
6.2 用户登录
支持：
- 手机号 + 密码。
- 手机验证码。
- 邮箱登录。
- Access Token。
- Refresh Token。
- 登录设备记录。
- 登录异常检测。
6.3 用户信息
功能	说明
基础资料	昵称、头像、性别等
收货地址	新增、修改、删除
默认地址	一个用户默认地址
登录记录	登录时间、设备、IP
账户安全	密码修改、退出登录
用户状态	正常、冻结、注销

6.4 业务规则
- 用户注销后需要执行数据保留和匿名化策略。
- 收货地址必须进行字段校验。
- 订单必须保存下单时的地址快照。
- 用户冻结后禁止创建新交易，但历史订单仍然可以查询。
7. 商品中心
7.1 商品模型
商品采用 SPU + SKU 模型。
- SPU：标准产品信息。
- SKU：实际可销售的商品规格。
- SKU 是库存、价格和订单购买的基本单位。
例如：
SPU	SKU	规格
iPhone	SKU001	黑色 128G
iPhone	SKU002	黑色 256G
iPhone	SKU003	白色 128G

7.2 商品管理功能
功能	说明
商品类目	多级分类
品牌管理	品牌资料
SPU 管理	产品基本信息
SKU 管理	规格和销售属性
商品图片	主图、详情图
商品详情	富文本或结构化内容
商品价格	销售价、划线价
商品上下架	上架、下架
商品审核	平台审核
商品标签	推荐、新品、热销
商品属性	品牌、型号、材质等

7.3 商品状态
DRAFT       草稿
PENDING     待审核
APPROVED    审核通过
REJECTED    审核驳回
ON_SALE     销售中
OFF_SALE    已下架
DELETED     已删除

7.4 核心规则
1. 商品必须经过审核才能上架。
2. SKU 必须具有唯一业务编码。
3. SKU 规格组合必须满足唯一性。
4. 商品下架不允许新增购买。
5. 已有订单不能因为商品下架而丢失商品信息。
6. 订单必须保存商品名称、图片、规格、价格快照。
8. 商品搜索中心
功能需求
- 商品关键词搜索。
- 类目筛选。
- 品牌筛选。
- 价格区间筛选。
- 销量排序。
- 价格排序。
- 综合排序。
- 搜索历史。
- 热门搜索。
- 搜索建议。
- 分页查询。
技术要求
使用 Elasticsearch 建立商品搜索索引。

商品数据以 MySQL 为主数据源，采用可靠消息或 Outbox 机制同步 ES。

ES 不能作为商品核心交易数据的最终事实来源。
9. 购物车中心
9.1 功能需求
- 添加购物车。
- 修改购买数量。
- 删除商品。
- 批量删除。
- 商品选中。
- 全选。
- 购物车商品数量统计。
- 商品失效提醒。
- 商品价格变化提醒。
- 库存状态展示。
9.2 业务规则
1. 同一用户同一 SKU 原则上合并数量。
2. 购物车不能作为库存占用依据。
3. 商品下架后展示失效状态。
4. 商品价格变化时重新计算。
5. 提交订单前重新校验 SKU、价格和库存。
6. 购物车金额不等于最终支付金额。
10. 价格中心
价格中心负责统一商品交易计价。
10.1 价格组成
订单金额计算：
[
订单应付金额 =
商品金额 + 运费 - 优惠金额
]

其中：
[
商品金额 = \sum (SKU单价 \times 购买数量)
]

10.2 功能需求
- SKU 基础价格。
- 活动价格。
- 会员价格（预留）。
- 商品金额计算。
- 运费计算。
- 优惠金额计算。
- 应付金额计算。
- 订单价格快照。
10.3 重要规则
- 所有金额使用 Java BigDecimal。
- 数据库金额字段使用 DECIMAL。
- 禁止使用浮点数进行金额计算。
- 明确货币精度、舍入规则。
- 下单时保存计价明细。
- 支付金额必须与订单应付金额一致。
11. 营销中心
11.1 优惠券
优惠券类型：
类型	说明
满减券	满足金额条件后减免
折扣券	按比例优惠
无门槛券	满足使用范围即可抵扣
指定商品券	指定商品使用
指定类目券	指定分类使用

11.2 优惠券生命周期
未领取 → 已领取 → 已锁定 → 已使用
                   ↓
                 已释放

其他状态：
已过期、已作废

11.3 营销规则
- 限制领取数量。
- 限制用户领取次数。
- 限制有效时间。
- 限制商品范围。
- 限制最低消费金额。
- 防止重复领取。
- 下单锁定优惠券。
- 订单取消释放优惠券。
- 支付成功核销优惠券。
需要注意，优惠券锁定、核销和释放必须具有幂等性。
12. 交易中心
这是整个系统最重要的模块之一。

交易中心负责将用户购买意图转化为正式订单。
12.1 订单结算
用户进入结算页面时，需要执行：
1. 获取选中 SKU。
2. 校验商品销售状态。
3. 校验 SKU 是否有效。
4. 获取最新商品价格。
5. 校验购买数量。
6. 获取收货地址。
7. 计算商品金额。
8. 计算优惠金额。
9. 计算运费。
10. 计算最终应付金额。
11. 返回结算结果。
12.2 提交订单
请求示例：
{
  "requestId": "req_202612100001",
  "addressId": 10001,
  "items": [
    {
      "skuId": 20001,
      "quantity": 2
    }
  ],
  "couponIds": [30001]
}


核心处理流程：
接收下单请求
    ↓
验证用户身份
    ↓
校验幂等请求
    ↓
校验商品与 SKU
    ↓
重新执行价格计算
    ↓
校验优惠券
    ↓
校验库存
    ↓
预占库存
    ↓
创建父订单和子订单
    ↓
创建订单明细
    ↓
锁定优惠券
    ↓
创建支付单
    ↓
返回订单信息


12.3 订单提交规则
- 必须有有效用户身份。
- 必须存在有效 SKU。
- 购买数量必须符合限制。
- 商品必须允许销售。
- 收货地址必须有效。
- 订单金额必须重新计算。
- 订单创建必须幂等。
- 库存预占失败时不能生成有效待支付订单。
- 订单创建异常必须触发可靠补偿。
13. 订单中心
13.1 订单类型
- 普通订单。
- 多商品订单。
- 多商家订单。
- 多仓库履约订单。
- 部分发货订单。
- 部分退款订单。
13.2 订单状态机
#chatgpt-mermaid-_r_a9o_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(45, 45, 43);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_a9o_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_a9o_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_a9o_ .error-icon{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-_r_a9o_ .error-text{fill:rgb(45, 45, 43);stroke:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a9o_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_a9o_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_a9o_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_a9o_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_a9o_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_a9o_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_a9o_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a9o_ .marker.cross{stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a9o_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-_r_a9o_ p{margin:0;}#chatgpt-mermaid-_r_a9o_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a9o_ .cluster-label text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a9o_ .cluster-label span{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a9o_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_a9o_ .label text,#chatgpt-mermaid-_r_a9o_ span{fill:rgb(45, 45, 43);color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a9o_ .node rect,#chatgpt-mermaid-_r_a9o_ .node circle,#chatgpt-mermaid-_r_a9o_ .node ellipse,#chatgpt-mermaid-_r_a9o_ .node polygon,#chatgpt-mermaid-_r_a9o_ .node path{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_a9o_ .rough-node .label text,#chatgpt-mermaid-_r_a9o_ .node .label text,#chatgpt-mermaid-_r_a9o_ .image-shape .label,#chatgpt-mermaid-_r_a9o_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_a9o_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_a9o_ .rough-node .label,#chatgpt-mermaid-_r_a9o_ .node .label,#chatgpt-mermaid-_r_a9o_ .image-shape .label,#chatgpt-mermaid-_r_a9o_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_a9o_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_a9o_ .root .anchor path{fill:rgba(45, 45, 43, 0.494)!important;stroke-width:0;stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a9o_ .arrowheadPath{fill:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a9o_ .edgePath .path{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;}#chatgpt-mermaid-_r_a9o_ .flowchart-link{stroke:rgba(45, 45, 43, 0.494);fill:none;}#chatgpt-mermaid-_r_a9o_ .edgeLabel{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-_r_a9o_ .edgeLabel p{background-color:rgb(249, 249, 247);}#chatgpt-mermaid-_r_a9o_ .edgeLabel rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-_r_a9o_ .labelBkg{background-color:rgba(249, 249, 247, 0.5);}#chatgpt-mermaid-_r_a9o_ .cluster rect{fill:rgba(250, 250, 248, 0.96);stroke:rgba(45, 45, 43, 0.08);stroke-width:1px;}#chatgpt-mermaid-_r_a9o_ .cluster text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a9o_ .cluster span{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a9o_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgba(250, 250, 248, 0.96);border:1px solid rgba(45, 45, 43, 0.08);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_a9o_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a9o_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_a9o_ .icon-shape,#chatgpt-mermaid-_r_a9o_ .image-shape{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-_r_a9o_ .icon-shape p,#chatgpt-mermaid-_r_a9o_ .image-shape p{background-color:rgb(249, 249, 247);padding:2px;}#chatgpt-mermaid-_r_a9o_ .icon-shape .label rect,#chatgpt-mermaid-_r_a9o_ .image-shape .label rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-_r_a9o_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_a9o_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_a9o_ svg defs [id$="-barbEnd"]{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a9o_ g.stateGroup text{fill:rgb(79, 141, 247);stroke:none;font-size:10px;}#chatgpt-mermaid-_r_a9o_ g.stateGroup text{fill:rgb(45, 45, 43);stroke:none;font-size:10px;}#chatgpt-mermaid-_r_a9o_ g.stateGroup .state-title{font-weight:bolder;fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a9o_ g.stateGroup rect{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);}#chatgpt-mermaid-_r_a9o_ g.stateGroup line{stroke:rgba(45, 45, 43, 0.494);stroke-width:1;}#chatgpt-mermaid-_r_a9o_ .transition{stroke:rgba(45, 45, 43, 0.494);stroke-width:1;fill:none;}#chatgpt-mermaid-_r_a9o_ .stateGroup .composit{fill:transparent;border-bottom:1px;}#chatgpt-mermaid-_r_a9o_ .stateGroup .alt-composit{fill:#e0e0e0;border-bottom:1px;}#chatgpt-mermaid-_r_a9o_ .state-note{stroke:rgb(204, 125, 94);fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-_r_a9o_ .state-note text{fill:rgb(45, 45, 43);stroke:none;font-size:10px;}#chatgpt-mermaid-_r_a9o_ .stateLabel .box{stroke:none;stroke-width:0;fill:rgb(243, 233, 227);opacity:0.5;}#chatgpt-mermaid-_r_a9o_ .edgeLabel .label rect{fill:rgb(243, 233, 227);opacity:0.5;}#chatgpt-mermaid-_r_a9o_ .edgeLabel{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-_r_a9o_ .edgeLabel p{background-color:rgb(249, 249, 247);}#chatgpt-mermaid-_r_a9o_ .edgeLabel rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-_r_a9o_ .edgeLabel .label text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a9o_ .label div .edgeLabel{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a9o_ .stateLabel text{fill:rgb(45, 45, 43);font-size:10px;font-weight:bold;}#chatgpt-mermaid-_r_a9o_ .node circle.state-start{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a9o_ .node .fork-join{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a9o_ .node circle.state-end{fill:rgb(79, 141, 247);stroke:transparent;stroke-width:1.5;}#chatgpt-mermaid-_r_a9o_ .end-state-inner{fill:transparent;stroke-width:1.5;}#chatgpt-mermaid-_r_a9o_ .node rect{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_a9o_ .node polygon{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_a9o_ [id$="-barbEnd"]{fill:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_a9o_ .statediagram-cluster rect{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_a9o_ .cluster-label,#chatgpt-mermaid-_r_a9o_ .nodeLabel{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a9o_ .statediagram-cluster rect.outer{rx:5px;ry:5px;}#chatgpt-mermaid-_r_a9o_ .statediagram-state .divider{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-_r_a9o_ .statediagram-state .title-state{rx:5px;ry:5px;}#chatgpt-mermaid-_r_a9o_ .statediagram-cluster.statediagram-cluster .inner{fill:transparent;}#chatgpt-mermaid-_r_a9o_ .statediagram-cluster.statediagram-cluster-alt .inner{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-_r_a9o_ .statediagram-cluster .inner{rx:0;ry:0;}#chatgpt-mermaid-_r_a9o_ .statediagram-state rect.basic{rx:5px;ry:5px;}#chatgpt-mermaid-_r_a9o_ .statediagram-state rect.divider{stroke-dasharray:10,10;fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-_r_a9o_ .note-edge{stroke-dasharray:5;}#chatgpt-mermaid-_r_a9o_ .statediagram-note rect{fill:rgba(250, 250, 248, 0.96);stroke:rgb(204, 125, 94);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-_r_a9o_ .statediagram-note rect{fill:rgba(250, 250, 248, 0.96);stroke:rgb(204, 125, 94);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-_r_a9o_ .statediagram-note text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a9o_ .statediagram-note .nodeLabel{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a9o_ .statediagram .edgeLabel{color:red;}#chatgpt-mermaid-_r_a9o_ [id$="-dependencyStart"],#chatgpt-mermaid-_r_a9o_ [id$="-dependencyEnd"]{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);stroke-width:1;}#chatgpt-mermaid-_r_a9o_ .statediagramTitleText{text-anchor:middle;font-size:18px;fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_a9o_ [data-look="neo"].statediagram-cluster rect{fill:rgb(243, 233, 227);stroke:url(#chatgpt-mermaid-_r_a9o_-gradient);stroke-width:1;}#chatgpt-mermaid-_r_a9o_ [data-look="neo"].statediagram-cluster rect.outer{rx:5px;ry:5px;filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_a9o_ .node .neo-node{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-_r_a9o_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_a9o_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_a9o_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_a9o_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_a9o_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_a9o_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_a9o_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_a9o_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_a9o_ [data-look="neo"].node .neo-line path{stroke:rgb(79, 141, 247);filter:none;}#chatgpt-mermaid-_r_a9o_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_a9o_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_a9o_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_a9o_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_a9o_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_a9o_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_a9o_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_a9o_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}PENDING_PAYMENTPAIDCANCELLEDPROCESSINGSHIPPEDPARTIAL_SHIPPEDCOMPLETEDCLOSEDAFTER_SALE支付成功用户取消超时关单进入履约全部发货部分发货全部发货确认收货售后期限结束申请售后申请售后申请售后售后结束




实际实现中，订单状态和售后状态需要分开管理，避免售后流程覆盖正常履约状态。
13.3 订单管理功能
消费者端：
- 我的订单。
- 订单详情。
- 取消订单。
- 申请退款。
- 申请退货。
- 确认收货。
- 查看物流。
- 再次购买。
- 删除订单展示记录。
管理端：
- 订单列表。
- 订单详情。
- 订单状态查询。
- 订单异常处理。
- 订单备注。
- 订单拆分查询。
- 订单操作日志。
- 订单导出。
13.4 超时关单
例如：

订单创建后 30 分钟未支付：
1. 定时任务扫描超时订单。
2. 使用订单状态条件更新。
3. 只有待支付订单允许关闭。
4. 释放预占库存。
5. 释放优惠券。
6. 关闭支付单或处理支付中状态。
7. 写入订单状态日志。
特别需要处理关单和支付回调同时到达的并发竞争。

不能简单地认为定时任务执行成功就代表支付一定失败。
14. 库存中心
库存是电商系统最容易出现并发问题的领域之一。
14.1 库存模型
建议区分（销售库存账本，库存中心权威维护）：
库存类型	含义
销售账本总量（total）	仓内实物在库数量，含未支付预占与已支付待出库；支付确认不减
已预占（reserved）	已被订单预占、尚未支付确认的数量
已支付待出库（allocated）	已支付确认、尚未仓库出库的履约占用
锁定/不可售（locked）	质检、冻结、残次等不可售数量
可售（available）	当前可供销售数量，计算字段，禁止独立写入
累计出库（sold）	累计成功出库统计，不参与当前公式
物理在库	由仓储中心／WMS 独立账本维护，库存中心仅保留只读投影用于对账

基本关系：
[
可售库存 = 销售账本总量 - 已预占 - 已支付待出库 - 锁定/不可售
即 available = total - reserved - allocated - locked
]

**修订记录（2026-12-10，依据 `INVENTORY-DOC-SYNC-001`）**：修订前为“可售库存 = 实际库存 - 锁定库存 - 不可售库存”，其中“实际库存”容易被理解为仓库物理库存，且缺少 `allocated`；修订后明确为销售账本公式，物理在库独立建模，避免支付确认与仓库出库重复扣减。

14.2 核心功能
- 库存查询。
- 库存初始化。
- 库存增加。
- 库存预占。
- 库存确认扣减。
- 库存释放。
- 库存调整。
- 库存盘点。
- 库存流水。
- 库存预警。
- 多仓库存查询。
14.3 防超卖机制
使用数据库条件更新：
UPDATE inventory
SET available_stock = available_stock - #{quantity},
    locked_stock = locked_stock + #{quantity}
WHERE sku_id = #{skuId}
  AND warehouse_id = #{warehouseId}
  AND available_stock >= #{quantity};


判断受影响行数：
- 1 行：预占成功。
- 0 行：库存不足或记录不存在。
生产实现还需要保证库存更新与库存流水在同一个本地数据库事务内完成。
14.4 库存核心规则
1. 禁止库存出现负数。
2. 每次库存变更必须记录流水。
3. 同一个业务请求不能重复预占。
4. 库存释放必须幂等。
5. 支付成功后只能确认对应的预占记录。
6. 取消订单只能释放未确认的库存。
7. 定时执行库存一致性检查。
8. 支持多仓库库存隔离。
15. 支付中心
15.1 支付方式
- 微信支付。
- 支付宝。
- 银行卡或其他支付渠道（预留）。
- 模拟支付（开发测试环境）。
15.2 支付流程
支付渠道支付中心订单中心用户支付渠道支付中心订单中心用户#chatgpt-mermaid-_r_aa4_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(45, 45, 43);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_aa4_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_aa4_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_aa4_ .error-icon{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-_r_aa4_ .error-text{fill:rgb(45, 45, 43);stroke:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aa4_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_aa4_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_aa4_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_aa4_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_aa4_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_aa4_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_aa4_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_aa4_ .marker.cross{stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_aa4_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-_r_aa4_ p{margin:0;}#chatgpt-mermaid-_r_aa4_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aa4_ .cluster-label text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aa4_ .cluster-label span{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aa4_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_aa4_ .label text,#chatgpt-mermaid-_r_aa4_ span{fill:rgb(45, 45, 43);color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aa4_ .node rect,#chatgpt-mermaid-_r_aa4_ .node circle,#chatgpt-mermaid-_r_aa4_ .node ellipse,#chatgpt-mermaid-_r_aa4_ .node polygon,#chatgpt-mermaid-_r_aa4_ .node path{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_aa4_ .rough-node .label text,#chatgpt-mermaid-_r_aa4_ .node .label text,#chatgpt-mermaid-_r_aa4_ .image-shape .label,#chatgpt-mermaid-_r_aa4_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_aa4_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_aa4_ .rough-node .label,#chatgpt-mermaid-_r_aa4_ .node .label,#chatgpt-mermaid-_r_aa4_ .image-shape .label,#chatgpt-mermaid-_r_aa4_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_aa4_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_aa4_ .root .anchor path{fill:rgba(45, 45, 43, 0.494)!important;stroke-width:0;stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_aa4_ .arrowheadPath{fill:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_aa4_ .edgePath .path{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;}#chatgpt-mermaid-_r_aa4_ .flowchart-link{stroke:rgba(45, 45, 43, 0.494);fill:none;}#chatgpt-mermaid-_r_aa4_ .edgeLabel{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-_r_aa4_ .edgeLabel p{background-color:rgb(249, 249, 247);}#chatgpt-mermaid-_r_aa4_ .edgeLabel rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-_r_aa4_ .labelBkg{background-color:rgba(249, 249, 247, 0.5);}#chatgpt-mermaid-_r_aa4_ .cluster rect{fill:rgba(250, 250, 248, 0.96);stroke:rgba(45, 45, 43, 0.08);stroke-width:1px;}#chatgpt-mermaid-_r_aa4_ .cluster text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aa4_ .cluster span{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aa4_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgba(250, 250, 248, 0.96);border:1px solid rgba(45, 45, 43, 0.08);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_aa4_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aa4_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_aa4_ .icon-shape,#chatgpt-mermaid-_r_aa4_ .image-shape{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-_r_aa4_ .icon-shape p,#chatgpt-mermaid-_r_aa4_ .image-shape p{background-color:rgb(249, 249, 247);padding:2px;}#chatgpt-mermaid-_r_aa4_ .icon-shape .label rect,#chatgpt-mermaid-_r_aa4_ .image-shape .label rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-_r_aa4_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_aa4_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_aa4_ .node .neo-node{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_aa4_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_aa4_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_aa4_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_aa4_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].node .neo-line path{stroke:rgb(79, 141, 247);filter:none;}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_aa4_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_aa4_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_aa4_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_aa4_ .actor{stroke:rgb(79, 141, 247);fill:rgb(243, 233, 227);stroke-width:1;}#chatgpt-mermaid-_r_aa4_ rect.actor.outer-path[data-look="neo"]{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aa4_ rect.note[data-look="neo"]{stroke:rgb(204, 125, 94);fill:rgba(250, 250, 248, 0.96);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aa4_ text.actor>tspan{fill:rgb(45, 45, 43);stroke:none;}#chatgpt-mermaid-_r_aa4_ .actor-line{stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_aa4_ .innerArc{stroke-width:1.5;stroke-dasharray:none;}#chatgpt-mermaid-_r_aa4_ .messageLine0{stroke-width:1.5;stroke-dasharray:none;stroke:rgb(116, 116, 114);}#chatgpt-mermaid-_r_aa4_ .messageLine1{stroke-width:1.5;stroke-dasharray:2,2;stroke:rgb(116, 116, 114);}#chatgpt-mermaid-_r_aa4_ [id$="-arrowhead"] path{fill:rgb(116, 116, 114);stroke:rgb(116, 116, 114);}#chatgpt-mermaid-_r_aa4_ .sequenceNumber{fill:rgb(249, 249, 247);}#chatgpt-mermaid-_r_aa4_ [id$="-sequencenumber"]{fill:rgb(116, 116, 114);}#chatgpt-mermaid-_r_aa4_ [id$="-crosshead"] path{fill:rgb(116, 116, 114);stroke:rgb(116, 116, 114);}#chatgpt-mermaid-_r_aa4_ .messageText{fill:rgb(45, 45, 43);stroke:none;}#chatgpt-mermaid-_r_aa4_ .labelBox{stroke:rgba(45, 45, 43, 0.08);fill:rgb(249, 249, 247);filter:none;}#chatgpt-mermaid-_r_aa4_ .labelText,#chatgpt-mermaid-_r_aa4_ .labelText>tspan{fill:rgb(45, 45, 43);stroke:none;}#chatgpt-mermaid-_r_aa4_ .loopText,#chatgpt-mermaid-_r_aa4_ .loopText>tspan{fill:rgb(45, 45, 43);stroke:none;}#chatgpt-mermaid-_r_aa4_ .sectionTitle,#chatgpt-mermaid-_r_aa4_ .sectionTitle>tspan{fill:rgb(45, 45, 43);stroke:none;}#chatgpt-mermaid-_r_aa4_ .loopLine{stroke-width:2px;stroke-dasharray:2,2;stroke:rgba(45, 45, 43, 0.08);fill:rgba(45, 45, 43, 0.08);}#chatgpt-mermaid-_r_aa4_ .note{stroke:rgb(204, 125, 94);fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-_r_aa4_ .noteText,#chatgpt-mermaid-_r_aa4_ .noteText>tspan{fill:rgb(45, 45, 43);stroke:none;font-weight:normal;}#chatgpt-mermaid-_r_aa4_ .activation0{fill:rgba(250, 250, 248, 0.96);stroke:hsla(60, 16.6666666667%, 87.6470588235%, 0.96);}#chatgpt-mermaid-_r_aa4_ .activation1{fill:rgba(250, 250, 248, 0.96);stroke:hsla(60, 16.6666666667%, 87.6470588235%, 0.96);}#chatgpt-mermaid-_r_aa4_ .activation2{fill:rgba(250, 250, 248, 0.96);stroke:hsla(60, 16.6666666667%, 87.6470588235%, 0.96);}#chatgpt-mermaid-_r_aa4_ .actorPopupMenu{position:absolute;}#chatgpt-mermaid-_r_aa4_ .actorPopupMenuPanel{position:absolute;fill:rgb(243, 233, 227);box-shadow:0px 8px 16px 0px rgba(0,0,0,0.2);filter:drop-shadow(3px 5px 2px rgb(0 0 0 / 0.4));}#chatgpt-mermaid-_r_aa4_ .actor-man circle,#chatgpt-mermaid-_r_aa4_ line{fill:rgb(243, 233, 227);stroke-width:2px;}#chatgpt-mermaid-_r_aa4_ g rect.rect{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));stroke:rgb(79, 141, 247);}#chatgpt-mermaid-_r_aa4_ .node .neo-node{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_aa4_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_aa4_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_aa4_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_aa4_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].node .neo-line path{stroke:rgb(79, 141, 247);filter:none;}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_aa4_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_aa4_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aa4_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_aa4_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_aa4_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}提交订单创建支付单返回支付参数发起支付支付异步回调验证签名和金额幂等处理通知订单支付成功更新订单状态支付成功




15.3 支付业务规则
- 每个支付单有唯一业务编号。
- 支付金额必须与订单金额一致。
- 支付回调必须验证签名。
- 必须验证支付渠道交易号。
- 必须防止重复回调。
- 支付成功只能确认一次。
- 支付失败不能直接修改为已支付。
- 支付状态需要定期主动查询渠道进行核验。
- 支付通知不能依赖前端页面跳转结果。
15.4 支付状态
CREATED       已创建
PAYING        支付中
SUCCESS       支付成功
FAILED        支付失败
CLOSED        已关闭
REFUNDING     退款中
PART_REFUNDED 部分退款
REFUNDED      全额退款

16. 仓储履约中心
16.1 仓储管理
- 仓库管理。
- 仓库区域管理。
- 库位管理。
- 仓库人员管理。
- 仓库库存管理。
- 入库管理。
- 出库管理。
- 盘点管理。
16.2 履约流程
支付成功
  ↓
生成履约任务
  ↓
分配仓库
  ↓
生成拣货单
  ↓
仓库拣货
  ↓
商品复核
  ↓
打包
  ↓
生成发货单
  ↓
生成物流运单
  ↓
仓库出库
  ↓
物流交接


16.3 履约业务规则
- 一个订单允许多个履约单。
- 一个履约单可以包含多个商品明细。
- 同一订单允许部分发货。
- 发货必须记录物流公司和运单号。
- 出库操作必须记录库存流水。
- 发货信息必须同步订单中心。
- 发货失败需要支持重新处理。
17. 物流中心
功能需求
- 物流公司管理。
- 运单创建。
- 运单查询。
- 物流轨迹。
- 物流状态同步。
- 签收信息。
- 异常物流处理。
- 物流超时预警。
物流状态
CREATED       已创建
PICKED_UP     已揽收
IN_TRANSIT    运输中
OUT_FOR_DELIVERY 派送中
DELIVERED     已签收
EXCEPTION     配送异常
RETURNED      已退回

物流轨迹需要保留完整历史，不应只更新当前状态。
18. 售后中心
18.1 售后类型
类型	说明
仅退款	不需要退回商品
退货退款	用户退回商品后退款
换货	用户寄回商品并重新发货
补发	部分商品缺失或损坏时补发

18.2 售后流程
#chatgpt-mermaid-_r_aan_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(45, 45, 43);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_aan_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_aan_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_aan_ .error-icon{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-_r_aan_ .error-text{fill:rgb(45, 45, 43);stroke:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aan_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_aan_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_aan_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_aan_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_aan_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_aan_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_aan_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_aan_ .marker.cross{stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_aan_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-_r_aan_ p{margin:0;}#chatgpt-mermaid-_r_aan_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aan_ .cluster-label text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aan_ .cluster-label span{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aan_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_aan_ .label text,#chatgpt-mermaid-_r_aan_ span{fill:rgb(45, 45, 43);color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aan_ .node rect,#chatgpt-mermaid-_r_aan_ .node circle,#chatgpt-mermaid-_r_aan_ .node ellipse,#chatgpt-mermaid-_r_aan_ .node polygon,#chatgpt-mermaid-_r_aan_ .node path{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_aan_ .rough-node .label text,#chatgpt-mermaid-_r_aan_ .node .label text,#chatgpt-mermaid-_r_aan_ .image-shape .label,#chatgpt-mermaid-_r_aan_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_aan_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_aan_ .rough-node .label,#chatgpt-mermaid-_r_aan_ .node .label,#chatgpt-mermaid-_r_aan_ .image-shape .label,#chatgpt-mermaid-_r_aan_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_aan_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_aan_ .root .anchor path{fill:rgba(45, 45, 43, 0.494)!important;stroke-width:0;stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_aan_ .arrowheadPath{fill:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_aan_ .edgePath .path{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;}#chatgpt-mermaid-_r_aan_ .flowchart-link{stroke:rgba(45, 45, 43, 0.494);fill:none;}#chatgpt-mermaid-_r_aan_ .edgeLabel{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-_r_aan_ .edgeLabel p{background-color:rgb(249, 249, 247);}#chatgpt-mermaid-_r_aan_ .edgeLabel rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-_r_aan_ .labelBkg{background-color:rgba(249, 249, 247, 0.5);}#chatgpt-mermaid-_r_aan_ .cluster rect{fill:rgba(250, 250, 248, 0.96);stroke:rgba(45, 45, 43, 0.08);stroke-width:1px;}#chatgpt-mermaid-_r_aan_ .cluster text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aan_ .cluster span{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aan_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgba(250, 250, 248, 0.96);border:1px solid rgba(45, 45, 43, 0.08);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_aan_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_aan_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_aan_ .icon-shape,#chatgpt-mermaid-_r_aan_ .image-shape{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-_r_aan_ .icon-shape p,#chatgpt-mermaid-_r_aan_ .image-shape p{background-color:rgb(249, 249, 247);padding:2px;}#chatgpt-mermaid-_r_aan_ .icon-shape .label rect,#chatgpt-mermaid-_r_aan_ .image-shape .label rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-_r_aan_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_aan_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_aan_ .node .neo-node{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-_r_aan_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_aan_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_aan_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_aan_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aan_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_aan_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_aan_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_aan_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aan_ [data-look="neo"].node .neo-line path{stroke:rgb(79, 141, 247);filter:none;}#chatgpt-mermaid-_r_aan_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_aan_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aan_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_aan_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_aan_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aan_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_aan_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_aan_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(204, 125, 94);}#chatgpt-mermaid-_r_aan_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(204, 125, 94);}#chatgpt-mermaid-_r_aan_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_aan_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_aan_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(249, 249, 247);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_aan_ .node rect,#chatgpt-mermaid-_r_aan_ .node circle,#chatgpt-mermaid-_r_aan_ .node ellipse,#chatgpt-mermaid-_r_aan_ .node polygon,#chatgpt-mermaid-_r_aan_ .node path{fill:rgb(243, 233, 227);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_aan_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_aan_ .mermaid-decision .label-container{fill:rgb(249, 249, 247);stroke:rgb(79, 141, 247);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_aan_ .edgePaths .flowchart-link{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_aan_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_aan_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}用户提交售后申请售后单创建平台或商家审核审核结果售后关闭售后类型执行退款用户寄回商品商家确认收货退货入库重新发货售后完成驳回通过仅退款退货退款换货




18.3 业务规则
- 售后申请必须关联原订单明细。
- 退款金额不得超过该明细可退金额。
- 支持部分商品退款。
- 支持部分数量退款。
- 同一商品数量不能重复申请超额退款。
- 退款需要经过支付渠道。
- 退款成功需要更新订单和售后状态。
- 售后操作必须保留完整日志。
19. 财务中心
19.1 功能需求
- 支付流水管理。
- 退款流水管理。
- 交易对账。
- 退款对账。
- 商家结算。
- 平台佣金。
- 结算明细。
- 财务报表。
- 异常账单处理。
19.2 对账流程
获取平台支付记录
      ↓
获取第三方渠道账单
      ↓
按照交易号匹配
      ↓
金额和状态校验
      ↓
生成对账结果
      ↓
发现差异
      ↓
生成差错单
      ↓
人工或自动处理
      ↓
记录处理结果


注意区分：
- 订单金额。
- 用户实际支付金额。
- 支付渠道结算金额。
- 平台服务费。
- 商家应结金额。
- 退款金额。
不能将订单表简单当作财务账本。
20. 平台管理中心
20.1 RBAC 权限体系
使用 RBAC 权限模型。

核心实体：
- 用户。
- 角色。
- 菜单。
- 权限。
- 用户角色关联。
- 角色权限关联。
20.2 功能需求
功能	说明
用户管理	管理平台账号
角色管理	创建和修改角色
菜单管理	菜单配置
权限管理	接口权限配置
数据权限	按商家、仓库等隔离数据
操作日志	记录敏感操作
登录日志	记录用户登录
参数配置	平台业务参数
字典管理	系统数据字典

需要区分菜单权限、接口权限和数据权限，不能只在前端隐藏菜单就认为权限控制完成。

第四部分：React 前端产品设计
21. 前端技术架构
21.1 技术选型
技术	选型	用途
核心框架	React 19	UI 构建
开发语言	TypeScript	类型安全
构建工具	Vite	工程构建
UI 组件库	Ant Design	管理端组件
路由	React Router	路由管理
服务端状态	TanStack Query	接口数据管理
客户端状态	Zustand	本地状态管理
请求工具	Axios	HTTP 请求
表单	React Hook Form	表单管理
数据校验	Zod	参数校验
图表	ECharts	数据可视化
样式	Tailwind CSS / CSS Modules	页面样式
测试	Vitest + Playwright	单元和端到端测试

21.2 前端项目结构
建议采用 Monorepo，统一维护商城、运营、商家和仓储端。
frontend/
├── apps/
│   ├── mall/                  # 用户商城
│   ├── admin/                 # 平台管理端
│   ├── merchant/              # 商家管理端
│   └── warehouse/             # 仓储履约端
│
├── packages/
│   ├── ui/                    # 公共 UI 组件
│   ├── api/                   # API 请求封装
│   ├── types/                 # 类型定义
│   ├── hooks/                 # 公共 Hooks
│   ├── utils/                 # 工具函数
│   ├── constants/             # 常量
│   └── permissions/           # 权限处理
│
├── package.json
└── pnpm-workspace.yaml


21.3 前端业务目录
以平台管理端为例：
admin/src/
├── api/
│   ├── user/
│   ├── product/
│   ├── order/
│   ├── inventory/
│   ├── payment/
│   └── finance/
│
├── components/
├── layouts/
├── pages/
│   ├── dashboard/
│   ├── user/
│   ├── product/
│   ├── order/
│   ├── inventory/
│   ├── merchant/
│   ├── marketing/
│   ├── after-sale/
│   ├── finance/
│   └── system/
│
├── router/
├── stores/
├── hooks/
├── types/
└── utils/


21.4 前端设计规范
必须统一：
1. 页面布局规范。
2. 按钮操作规范。
3. 表格规范。
4. 表单规范。
5. 弹窗规范。
6. 分页规范。
7. 状态标签规范。
8. 加载状态规范。
9. 空数据状态规范。
10. 异常提示规范。
21.5 页面设计要求
以订单管理页面为例：
订单管理
运营管理端 · 页面结构示意
订单总数
12,580

待支付
328

待发货
156


订单筛选




订单状态

支付方式


订单列表
订单编号	金额	状态
ORD001	¥299	待支付
ORD002	¥599	待发货
ORD003	¥199	已完成

仅展示管理页面的信息层级和交互结构，金额及订单为示例数据。

第五部分：Java 后端技术架构
22. 后端技术选型
分类	技术	主要用途
开发语言	Java 21	后端开发
基础框架	Spring Boot 3	应用框架
Web	Spring MVC	HTTP API
安全	Spring Security	认证授权
参数校验	Jakarta Validation	请求校验
ORM	MyBatis-Plus	数据访问
数据库	MySQL 8	核心业务存储
缓存	Redis 7	缓存、分布式协调
消息队列	RocketMQ	异步消息
搜索	Elasticsearch	商品检索
定时任务	XXL-JOB 或 Spring Scheduler	定时任务
数据库迁移	Flyway	Schema 版本管理
API 文档	Springdoc OpenAPI	接口文档
对象存储	S3 兼容存储	商品图片、文件
日志	SLF4J + Logback	应用日志
监控	Prometheus + Grafana	指标监控
链路追踪	OpenTelemetry	分布式追踪
部署	Docker + Kubernetes	容器化部署

23. 后端架构模式
首期采用模块化单体架构。
#chatgpt-mermaid-_r_abs_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(45, 45, 43);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_abs_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_abs_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_abs_ .error-icon{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-_r_abs_ .error-text{fill:rgb(45, 45, 43);stroke:rgb(45, 45, 43);}#chatgpt-mermaid-_r_abs_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_abs_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_abs_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_abs_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_abs_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_abs_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_abs_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_abs_ .marker.cross{stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_abs_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-_r_abs_ p{margin:0;}#chatgpt-mermaid-_r_abs_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_abs_ .cluster-label text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_abs_ .cluster-label span{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_abs_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_abs_ .label text,#chatgpt-mermaid-_r_abs_ span{fill:rgb(45, 45, 43);color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_abs_ .node rect,#chatgpt-mermaid-_r_abs_ .node circle,#chatgpt-mermaid-_r_abs_ .node ellipse,#chatgpt-mermaid-_r_abs_ .node polygon,#chatgpt-mermaid-_r_abs_ .node path{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_abs_ .rough-node .label text,#chatgpt-mermaid-_r_abs_ .node .label text,#chatgpt-mermaid-_r_abs_ .image-shape .label,#chatgpt-mermaid-_r_abs_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_abs_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_abs_ .rough-node .label,#chatgpt-mermaid-_r_abs_ .node .label,#chatgpt-mermaid-_r_abs_ .image-shape .label,#chatgpt-mermaid-_r_abs_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_abs_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_abs_ .root .anchor path{fill:rgba(45, 45, 43, 0.494)!important;stroke-width:0;stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_abs_ .arrowheadPath{fill:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_abs_ .edgePath .path{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;}#chatgpt-mermaid-_r_abs_ .flowchart-link{stroke:rgba(45, 45, 43, 0.494);fill:none;}#chatgpt-mermaid-_r_abs_ .edgeLabel{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-_r_abs_ .edgeLabel p{background-color:rgb(249, 249, 247);}#chatgpt-mermaid-_r_abs_ .edgeLabel rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-_r_abs_ .labelBkg{background-color:rgba(249, 249, 247, 0.5);}#chatgpt-mermaid-_r_abs_ .cluster rect{fill:rgba(250, 250, 248, 0.96);stroke:rgba(45, 45, 43, 0.08);stroke-width:1px;}#chatgpt-mermaid-_r_abs_ .cluster text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_abs_ .cluster span{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_abs_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgba(250, 250, 248, 0.96);border:1px solid rgba(45, 45, 43, 0.08);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_abs_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_abs_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_abs_ .icon-shape,#chatgpt-mermaid-_r_abs_ .image-shape{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-_r_abs_ .icon-shape p,#chatgpt-mermaid-_r_abs_ .image-shape p{background-color:rgb(249, 249, 247);padding:2px;}#chatgpt-mermaid-_r_abs_ .icon-shape .label rect,#chatgpt-mermaid-_r_abs_ .image-shape .label rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-_r_abs_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_abs_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_abs_ .node .neo-node{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-_r_abs_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_abs_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_abs_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_abs_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_abs_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_abs_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_abs_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_abs_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_abs_ [data-look="neo"].node .neo-line path{stroke:rgb(79, 141, 247);filter:none;}#chatgpt-mermaid-_r_abs_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_abs_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_abs_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_abs_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_abs_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_abs_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_abs_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_abs_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(204, 125, 94);}#chatgpt-mermaid-_r_abs_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(204, 125, 94);}#chatgpt-mermaid-_r_abs_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_abs_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_abs_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(249, 249, 247);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_abs_ .node rect,#chatgpt-mermaid-_r_abs_ .node circle,#chatgpt-mermaid-_r_abs_ .node ellipse,#chatgpt-mermaid-_r_abs_ .node polygon,#chatgpt-mermaid-_r_abs_ .node path{fill:rgb(243, 233, 227);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_abs_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_abs_ .mermaid-decision .label-container{fill:rgb(249, 249, 247);stroke:rgb(79, 141, 247);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_abs_ .edgePaths .flowchart-link{stroke:rgba(45, 45, 43, 0.494);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_abs_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_abs_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}React 前端API Gateway / NginxSpring Boot 应用用户模块商品模块购物车模块交易模块订单模块库存模块支付模块履约模块售后模块财务模块MySQLRedisRocketMQElasticsearch对象存储




模块化单体不代表所有代码混在一起。

每个业务模块必须有明确的：
- 领域职责。
- 业务模型。
- 服务接口。
- 数据访问边界。
- 事件定义。
- 异常处理规范。
未来可以将订单、库存、支付、商品搜索等模块独立拆分为微服务。
24. 后端工程结构
backend/
├── pom.xml
│
├── common/
│   ├── common-core/
│   ├── common-web/
│   ├── common-security/
│   ├── common-redis/
│   ├── common-mq/
│   └── common-database/
│
├── modules/
│   ├── user/
│   ├── product/
│   ├── search/
│   ├── cart/
│   ├── pricing/
│   ├── marketing/
│   ├── trade/
│   ├── order/
│   ├── inventory/
│   ├── payment/
│   ├── warehouse/
│   ├── logistics/
│   ├── aftersale/
│   ├── finance/
│   └── admin/
│
├── application/
│
├── bootstrap/
│
└── infrastructure/


业务模块内部建议统一分层：
order/
├── interfaces/
│   ├── controller/
│   ├── request/
│   └── response/
│
├── application/
│   ├── service/
│   ├── command/
│   ├── query/
│   └── event/
│
├── domain/
│   ├── model/
│   ├── service/
│   ├── repository/
│   └── event/
│
└── infrastructure/
    ├── persistence/
    ├── repository/
    ├── mq/
    └── external/


这里采用领域分层思路，避免 Controller 直接操作 Mapper，也避免跨模块直接访问其他模块的数据库表。

第六部分：核心技术设计要求
25. 分布式事务与最终一致性
涉及业务：
- 订单创建。
- 库存预占。
- 优惠券锁定。
- 支付成功。
- 订单状态变更。
- 退款处理。
采用本地事务 + 可靠消息 + 状态机 + 补偿机制。

重点：
1. 本地数据库事务保证本模块数据原子性。
2. Outbox 保证业务事件可靠发布。
3. 消费者必须支持幂等。
4. 失败消息支持重试。
5. 超过重试次数进入死信或人工处理。
6. 定时任务检查长时间未完成的业务。
7. 补偿操作必须具备幂等性。
26. 幂等机制
所有重要交易操作必须考虑幂等。
场景	幂等依据
提交订单	用户 + requestId
库存预占	reservationNo
库存释放	reservationNo + 操作类型
支付回调	渠道交易号 + 回调事件
退款请求	refundNo
消息消费	eventId
订单取消	orderNo + 状态条件

不能只依靠 Redis 锁来保证所有幂等问题。

应优先使用数据库唯一约束和状态条件更新，Redis 锁用于适合的并发协调场景。
27. 分布式锁
适用场景：
- 库存批量处理。
- 定时任务互斥。
- 部分资源协调。
- 对账任务互斥。
要求：
- 使用明确的锁 Key。
- 设置合理租约。
- 支持自动续期或安全超时。
- 使用唯一锁持有者标识。
- 释放锁时校验持有者。
- 避免锁过期后旧线程继续修改数据。
- 关键数据更新仍应依赖数据库条件和版本校验。
28. 缓存设计
采用 Cache Aside 模式。

适合缓存：
- 商品详情。
- 商品类目。
- 品牌信息。
- 热门搜索。
- 商品列表。
- 运营配置。
不应直接将缓存作为以下数据的唯一事实来源：
- 订单状态。
- 支付结果。
- 库存最终数量。
- 退款结果。
- 财务流水。
需要处理：
- 缓存穿透。
- 缓存击穿。
- 缓存雪崩。
- 缓存更新延迟。
- 热 Key。
- 数据一致性。
29. 高并发与防超卖
必须具备：
1. 数据库条件更新。
2. 库存预占模型。
3. 订单提交幂等。
4. Redis 限流。
5. MQ 异步削峰。
6. 数据库连接池治理。
7. 热点 SKU 保护。
8. 超时订单自动释放。
9. 库存流水核对。
10. 异常交易补偿。
注意：MQ 削峰不能替代库存原子扣减，Redis 分布式锁也不能替代库存数据库约束。
30. 分库分表
为未来数据规模增长预留分库分表能力。

重点关注：
- 订单主表。
- 订单明细表。
- 支付流水表。
- 库存流水表。
- 操作日志表。
初期可以使用 MySQL 单库分表或单库单表，根据压测数据决定。

分片设计必须提前明确：
- 分片键。
- 查询路由。
- 唯一 ID。
- 跨分片查询。
- 分页方案。
- 数据迁移方案。
- 数据归档方案。
不能为了体现技术复杂度而在业务尚未达到规模时直接引入分布式数据库。
第七部分：数据库设计规划
31. 数据库总体设计
建议按照业务领域划分数据表。
31.1 用户领域
表名	说明
sys_user	平台用户
user_profile	用户资料
user_address	收货地址
user_login_log	登录日志
user_account	用户账户

31.2 商品领域
表名	说明
product_spu	SPU 主表
product_sku	SKU 主表
product_category	商品分类
product_brand	品牌
product_attribute	商品属性
product_attribute_value	属性值
product_image	商品图片
product_sku_spec	SKU 规格
product_audit_log	商品审核记录

31.3 购物车领域
表名	说明
cart	购物车
cart_item	购物车明细

31.4 营销领域
表名	说明
marketing_activity	营销活动
coupon_template	优惠券模板
user_coupon	用户优惠券
coupon_usage_record	优惠券使用记录
discount_rule	优惠规则

31.5 交易和订单领域
表名	说明
trade_order	父订单
order_sub	子订单
order_item	订单明细
order_status_log	订单状态日志
order_operate_log	订单操作记录
order_snapshot	订单交易快照
order_split_record	订单拆分记录

31.6 库存领域
表名	说明
warehouse	仓库
warehouse_location	仓库库位
inventory	库存
inventory_reservation	库存预占
inventory_transaction	库存流水
inventory_adjustment	库存调整

31.7 支付领域
表名	说明
payment_order	支付单
payment_transaction	支付流水
payment_callback_log	支付回调记录
refund_order	退款单
refund_transaction	退款流水

31.8 履约和物流领域
表名	说明
fulfillment_order	履约单
picking_order	拣货单
shipment_order	发货单
logistics_company	物流公司
logistics_tracking	物流轨迹

31.9 售后和财务领域
表名	说明
after_sale_order	售后单
after_sale_item	售后明细
reconciliation_task	对账任务
reconciliation_detail	对账明细
merchant_settlement	商家结算单
financial_transaction	财务流水

31.10 系统管理领域
表名	说明
sys_role	角色
sys_permission	权限
sys_menu	菜单
sys_user_role	用户角色
sys_role_permission	角色权限
sys_operation_log	操作日志
sys_config	系统配置

以上是逻辑表规划，正式建库前还需要逐表确定字段、数据类型、索引、唯一约束、外键策略、数据归属和生命周期。
32. 数据库设计规范
必须统一以下规则：
设计项	规范
主键	BIGINT，采用统一 ID 生成方案
金额	DECIMAL(12,2)，按业务规模调整
时间	DATETIME(3) 或统一约定的时间类型
删除	逻辑删除需明确唯一索引策略
创建时间	created_at
修改时间	updated_at
状态	明确状态字典
版本号	version，适用于需要乐观锁的表
唯一约束	根据业务幂等要求建立
索引	根据实际查询路径设计

另外：
- 不要滥用外键。
- 不要将多个业务字段塞入一个 JSON 字段替代规范化模型。
- 订单必须保存快照。
- 库存必须有流水。
- 支付和退款必须有独立流水。
- 核心表必须明确数据保留周期。

第八部分：接口设计规范
33. API 统一规范
统一采用 RESTful API。

接口前缀：
/api/v1


示例：
模块	接口
用户	POST /api/v1/users/register
登录	POST /api/v1/auth/login
商品	GET /api/v1/products
商品详情	GET /api/v1/products/
购物车	POST /api/v1/cart/items
购物车列表	GET /api/v1/cart
订单试算	POST /api/v1/trades/preview
创建订单	POST /api/v1/trades/orders
订单详情	GET /api/v1/orders/
取消订单	POST /api/v1/orders//cancel
支付	POST /api/v1/payments
退款申请	POST /api/v1/after-sales
物流查询	GET /api/v1/orders//logistics

33.1 统一响应结构
{
  "code": "SUCCESS",
  "message": "操作成功",
  "data": {},
  "traceId": "trace-001"
}


33.2 统一错误码
错误码	含义
SUCCESS	成功
PARAM_ERROR	参数错误
UNAUTHORIZED	未登录
FORBIDDEN	无权限
PRODUCT_OFFLINE	商品已下架
SKU_NOT_FOUND	SKU 不存在
STOCK_NOT_ENOUGH	库存不足
ORDER_NOT_FOUND	订单不存在
ORDER_STATUS_ERROR	订单状态不允许操作
PAYMENT_FAILED	支付失败
IDEMPOTENT_CONFLICT	幂等请求冲突
SYSTEM_ERROR	系统异常

33.3 接口安全要求
- 所有受保护接口必须认证。
- 敏感接口必须进行权限校验。
- 提交订单必须进行幂等校验。
- 支付回调必须进行签名校验。
- 限制请求频率。
- 校验请求参数。
- 防止越权访问。
- 记录敏感操作日志。

第九部分：非功能需求
34. 性能指标
以下为首期容量规划目标，不代表未经压测即可保证的生产能力。
指标	目标
商品详情查询 P95	≤ 300ms
商品搜索 P95	≤ 500ms
购物车查询 P95	≤ 300ms
订单提交 P95	≤ 1s
普通查询可用性	≥ 99.9%
核心交易可用性	≥ 99.9%
核心交易数据丢失	不允许静默丢失
订单重复创建	不允许
库存超卖	不允许

性能测试必须明确机器规格、并发用户数、TPS、数据规模、缓存命中率和测试场景。
35. 安全需求
用户安全
- 密码使用安全哈希算法。
- Token 安全管理。
- 登录限流。
- 验证码防刷。
- 敏感信息脱敏。
交易安全
- 防止重复下单。
- 防止重复支付。
- 防止恶意退款。
- 防止金额篡改。
- 防止库存超卖。
- 防止优惠券重复使用。
系统安全
- RBAC 权限控制。
- 数据权限隔离。
- SQL 注入防护。
- XSS 防护。
- CSRF 防护（按认证方式实施）。
- 接口限流。
- 敏感配置加密。
- 审计日志。
36. 可观测性
系统必须监控：
- API 请求量。
- API 响应时间。
- 错误率。
- JVM 内存。
- GC。
- 数据库连接池。
- Redis 状态。
- MQ 消息积压。
- 订单创建成功率。
- 支付成功率。
- 库存预占失败率。
- 退款成功率。
- 履约超时率。
关键业务告警：
1. 支付回调持续失败。
2. 订单长时间处于支付中。
3. 库存预占和释放不一致。
4. MQ 消息大量积压。
5. 退款长期未完成。
6. 对账出现重大差异。
第十部分：业务规则与核心约束
37. 必须明确的核心决策
建议将以下内容纳入项目 ADR（架构决策记录）。
编号	决策主题	建议方案
DEC-01	初始架构	模块化单体
DEC-02	ID 生成	数据库号段模式或经过评估的分布式 ID 方案
DEC-03	订单模型	父订单 + 商家子订单 + 履约单
DEC-04	库存模型	可售库存 + 锁定库存 + 库存流水
DEC-05	订单一致性	本地事务 + Outbox + MQ
DEC-06	支付模型	支付单与订单分离
DEC-07	金额计算	BigDecimal + DECIMAL
DEC-08	缓存策略	Cache Aside
DEC-09	幂等策略	唯一约束 + 状态条件更新
DEC-10	搜索架构	MySQL 主数据 + Elasticsearch 索引

这些是本 PRD 的建议决策，正式实施时需要形成决策记录并明确责任模块、影响范围和验收条件。
38. 核心业务不变量
以下规则属于系统级约束，不能被普通业务代码随意绕过。
编号	不变量
INV-01	库存不能为负数
INV-02	同一业务请求不能重复创建订单
INV-03	支付成功金额必须与支付单金额一致
INV-04	同一支付渠道交易不能重复入账
INV-05	退款金额不能超过可退金额
INV-06	已释放的库存不能再次释放
INV-07	已确认扣减的预占不能再次扣减
INV-08	订单状态必须通过合法状态转换
INV-09	订单金额必须有完整计价快照
INV-10	财务流水不能被直接删除或覆盖


第十一部分：项目实施计划
39. 项目开发阶段
建议分为 8 个阶段。
1. 阶段一：项目基础建设
   P0
   - React 工程初始化。
   - Java 工程初始化。
   - 统一开发规范。
   - 数据库规范。
   - 认证授权。
   - 公共组件。
   - CI/CD 基础。
2. 阶段二：用户与商品中心
   P0
   - 用户注册登录。
   - 用户资料。
   - 商品类目。
   - SPU / SKU。
   - 商品上下架。
   - 商品详情。
   - 商品搜索。
3. 阶段三：购物车与营销中心
   P0 / P1
   - 购物车。
   - 价格计算。
   - 优惠券。
   - 满减活动。
   - 结算页面。
4. 阶段四：交易与订单中心
   P0
   - 订单试算。
   - 订单创建。
   - 父子订单。
   - 订单状态机。
   - 订单取消。
   - 超时关单。
5. 阶段五：库存与支付中心
   P0
   - 库存预占。
   - 库存释放。
   - 防超卖。
   - 支付单。
   - 支付回调。
   - 支付幂等。
   - 支付对账基础。
6. 阶段六：仓储与物流中心
   P1
   - 仓库管理。
   - 履约任务。
   - 拣货打包。
   - 发货。
   - 物流轨迹。
7. 阶段七：售后与财务中心
   P1
   - 售后申请。
   - 退款。
   - 退货。
   - 换货。
   - 财务对账。
   - 商家结算。
8. 阶段八：性能优化与生产部署
   P0
   - 并发压测。
   - 安全测试。
   - 故障演练。
   - 数据一致性验证。
   - 监控告警。
   - Docker 部署。
   - Kubernetes 部署。
40. 首期 MVP 验收标准
首期不能只做到页面能操作，而要做到业务真正闭环。
验收场景	通过条件
用户注册登录	可以完整注册、登录、退出
商品购买	能够正常浏览商品和 SKU
购物车	能够增加、修改、删除商品
订单结算	金额计算正确
订单提交	重复请求不会创建重复订单
库存预占	并发下单不会超卖
支付	支付结果可靠处理
超时关单	库存和优惠券正确释放
订单履约	支付成功后可进入履约
物流	能查询物流轨迹
售后	能发起退款并处理
权限	不同角色无法越权操作
财务	支付和退款流水可追溯
监控	关键交易异常可告警


第十二部分：测试与质量保障
41. 测试体系
测试类型	测试内容
单元测试	领域逻辑、价格计算、状态机
集成测试	数据库、Redis、MQ
接口测试	REST API
前端测试	组件、页面、交互
E2E 测试	完整购物和订单流程
并发测试	下单、库存、支付
安全测试	权限、注入、越权
性能测试	TPS、响应时间、资源使用
故障测试	MQ、Redis、数据库异常
数据一致性测试	订单、库存、支付和退款核对

42. 必须重点测试的异常场景
这些场景比普通 CRUD 更重要。
1. 用户连续点击提交订单。
2. 同一请求重复提交。
3. 两个用户同时购买最后一件商品。
4. 库存预占成功，但订单创建失败。
5. 订单取消与支付成功同时发生。
6. 支付渠道重复发送回调。
7. 支付成功，但本地服务更新失败。
8. MQ 消息重复消费。
9. MQ 消息消费失败。
10. 库存释放任务重复执行。
11. 退款回调重复到达。
12. 订单部分发货。
13. 多商品部分退款。
14. 数据库短暂不可用。
15. Redis 短暂不可用。
每个场景必须定义：
- 前置条件。
- 触发步骤。
- 预期状态。
- 数据库结果。
- 补偿行为。
- 验收标准。

第十三部分：交付物与项目文档体系
43. 项目文档目录
建议不要把所有需求、数据库和技术架构堆在一份 Markdown 中，而是建立独立文档体系。
大型电商交易与订单履约系统/
│
├── 00-项目总览/
│   ├── README.md
│   ├── 项目背景.md
│   ├── 项目范围.md
│   ├── 项目路线图.md
│   └── 术语表.md
│
├── 01-产品需求/
│   ├── PRD-总体需求.md
│   ├── PRD-用户中心.md
│   ├── PRD-商品中心.md
│   ├── PRD-购物车.md
│   ├── PRD-营销中心.md
│   ├── PRD-交易中心.md
│   ├── PRD-订单中心.md
│   ├── PRD-库存中心.md
│   ├── PRD-支付中心.md
│   ├── PRD-仓储履约.md
│   ├── PRD-物流中心.md
│   ├── PRD-售后中心.md
│   ├── PRD-财务中心.md
│   └── PRD-平台管理.md
│
├── 02-系统架构/
│   ├── 总体架构设计.md
│   ├── 前端架构设计.md
│   ├── 后端架构设计.md
│   ├── 领域模型设计.md
│   ├── 模块边界设计.md
│   ├── 消息架构设计.md
│   └── 部署架构设计.md
│
├── 03-数据库设计/
│   ├── 数据库总体设计.md
│   ├── 用户中心数据库.md
│   ├── 商品中心数据库.md
│   ├── 交易订单数据库.md
│   ├── 库存中心数据库.md
│   ├── 支付中心数据库.md
│   ├── 履约中心数据库.md
│   ├── 售后财务数据库.md
│   └── 数据库DDL/
│
├── 04-接口设计/
│   ├── API总体规范.md
│   ├── 用户接口.md
│   ├── 商品接口.md
│   ├── 购物车接口.md
│   ├── 交易接口.md
│   ├── 订单接口.md
│   ├── 库存接口.md
│   ├── 支付接口.md
│   ├── 履约接口.md
│   └── 售后接口.md
│
├── 05-技术规范/
│   ├── Java开发规范.md
│   ├── React开发规范.md
│   ├── TypeScript规范.md
│   ├── 数据库规范.md
│   ├── API规范.md
│   ├── 安全规范.md
│   └── 测试规范.md
│
├── 06-架构决策/
│   ├── ADR-001-模块化单体.md
│   ├── ADR-002-ID生成策略.md
│   ├── ADR-003-订单模型.md
│   ├── ADR-004-库存模型.md
│   └── ADR-005-最终一致性.md
│
├── 07-测试验收/
│   ├── 测试计划.md
│   ├── 功能测试用例.md
│   ├── 并发测试用例.md
│   ├── 数据一致性测试.md
│   └── 验收报告.md
│
├── 08-部署运维/
│   ├── Docker部署.md
│   ├── Kubernetes部署.md
│   ├── 监控告警.md
│   ├── 日志规范.md
│   └── 故障处理手册.md
│
└── 09-AI开发协作规范/
    ├── AI开发总规则.md
    ├── 需求执行规范.md
    ├── 代码生成规范.md
    ├── 数据库变更规范.md
    ├── 接口实现规范.md
    └── 自动验收规范.md


44. AI Agent 开发协作要求
项目还应该支持 Cursor、Claude Code 等 AI 编程工具协同开发。

需要制定以下规则：
1. 开发前必须阅读项目总览。
2. 编码前必须阅读对应模块 PRD。
3. 必须遵守模块边界。
4. 不允许擅自修改已经确定的架构决策。
5. 数据库变更必须同步更新 DDL 和数据库文档。
6. 接口变更必须同步更新 API 文档。
7. 业务状态变更必须同步更新状态机。
8. 每次开发必须编写测试。
9. 每次开发必须执行自动化验收。
10. 发现需求冲突必须先提交问题，不允许自行猜测。
建议建立需求追踪关系：
PRD 需求编号
    ↓
架构设计编号
    ↓
数据库表及字段
    ↓
API 接口编号
    ↓
代码模块
    ↓
测试用例编号
    ↓
验收结果


例如：
REQ-ORDER-001
    ↓
ARCH-ORDER-001
    ↓
DB-ORDER-001
    ↓
API-ORDER-001
    ↓
order.application.service
    ↓
TEST-ORDER-001


这样可以避免 AI 只完成页面或接口，却遗漏数据库、业务规则和异常处理。

第十四部分：项目最终建设目标
45. 完整交付目标
大型电商交易与订单履约系统
最终交付范围
React 前端

商城、运营、商家、仓储四端

Java 后端

领域模块化、交易业务服务

数据体系

MySQL、Redis、ES、业务流水

消息与任务

RocketMQ、Outbox、补偿任务

交易安全

幂等、防超卖、支付安全、权限

运维监控

日志、指标、链路、告警、压测



最终系统需要达到：
- 能够完整购买商品。
- 能够处理高并发订单。
- 能够保证库存不超卖。
- 能够正确处理支付和退款。
- 能够支持多商家、多仓库。
- 能够处理部分发货和部分退款。
- 能够完成财务对账。
- 能够支持运营人员管理。
- 能够通过自动化测试验证核心业务。
- 能够部署到生产环境并持续运维。

第十五部分：正式实施前需要冻结的设计事项
这份 PRD 已经明确了业务范围和技术方向，但它还属于总体需求基线，不应该直接拿来生成全部数据库 DDL 和 Java 代码。

正式进入开发前，建议优先冻结以下内容：
编号	需要冻结的事项	重要性
F-01	平台自营、第三方商家还是混合模式	P0
F-02	父订单、子订单、履约单的关系	P0
F-03	库存预占、确认扣减和释放时机	P0
F-04	订单取消与支付回调并发处理	P0
F-05	优惠券锁定、核销、释放规则	P0
F-06	多仓库分配和拆单策略	P1
F-07	部分退款与退款金额分摊	P1
F-08	商家结算与平台佣金规则	P1
F-09	分库分表的触发条件	P1
F-10	各业务模块的数据归属	P0

特别建议：先冻结交易、订单、库存、支付四个核心领域，再开始数据库设计。 这四个领域之间存在大量状态关联和并发竞争，前期设计错误，后续修改成本会非常高。

下一步建议
我建议将这份总体 PRD 作为项目的 PRD-总体需求.md，然后按以下顺序继续深化，而不是立即开始写代码：
推荐下一阶段工作顺序
1. 完善业务总体设计
   
   明确自营/多商家模式、业务角色、交易边界、业务规则。
2. 细化核心领域 PRD
   
   优先交易中心、订单中心、库存中心、支付中心。
3. 完成总体技术架构
   
   明确 Java 模块边界、React 四端架构、模块间调用方式。
4. 完成数据库设计
   
   逐表输出字段、类型、索引、唯一约束和 DDL。
5. 完成 API 设计
   
   逐接口定义请求、响应、错误码、权限和幂等要求。
6. 建立开发与验收规范
   
   让 AI Agent 能够按文档自主开发、测试和验收。

我的建议是：先把它建设成一套真正完整的企业级电商工程，而不是一个功能很多但业务逻辑不严谨的商城项目。
