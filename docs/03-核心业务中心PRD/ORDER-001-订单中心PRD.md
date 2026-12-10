ORDER-001：订单中心 PRD
阶段三 · 核心业务中心设计
V1.0 待评审

所属项目： 大型电商交易与订单履约系统
文档编号： ORDER-001
模块名称： 订单中心（Order Center）
上游模块： 交易中心、支付中心
下游模块： 库存中心、履约中心、售后中心、结算中心
核心经营模式： 平台自营 + 第三方多商家

本阶段从交易中心向订单中心推进。重点不是简单定义一张订单表，而是建立一套能够支撑多经营主体、多仓库、部分发货、部分退款的订单模型。

本 PRD 暂时采用以下设计基线：
- 一次交易对应一个父订单。
- 一个父订单包含一个或多个经营主体子订单。
- 子订单按经营主体拆分，不按仓库拆分。
- 一个子订单可以包含多个订单明细。
- 一个子订单可以产生多个履约单。
- 订单、支付、库存、履约、售后分别维护自己的状态。
- 订单金额采用下单时快照，不随商品当前价格变化。
DEC-BIZ-002 尚待正式确认，本文的订单层级是推荐方案，不提前标记为已冻结决策。

一、订单中心定位
1.1 模块职责
订单中心负责管理用户购买行为形成的正式订单及其生命周期。

核心职责：
1. 创建交易对应的父订单、子订单和订单明细。
2. 保存商品、价格、优惠、收货地址等订单快照。
3. 管理父订单和子订单的业务状态。
4. 管理订单取消、超时关闭和完成。
5. 管理订单与支付单、履约单、售后单的关联关系。
6. 支持部分发货、部分签收和部分退款的订单事实记录。
7. 向其他业务中心发布订单事件。
8. 提供消费者、商家和平台运营端订单查询能力。
1.2 职责边界
业务能力	归属中心
创建交易请求	交易中心
正式订单创建和状态	订单中心
支付渠道及支付结果	支付中心
库存预占、扣减、释放	库存中心
仓库分配及实际出库	履约中心
退货、换货、退款申请	售后中心
商家应收和结算	结算中心

订单中心可以保存支付、库存、履约和售后的业务关联编号及状态摘要，但不能把这些摘要作为对应业务的权威数据。
1.3 设计目标
编号	目标	验收要求
ORDER-G-001	多经营主体订单	支持自营及多个商家
ORDER-G-002	父子订单模型	关系清晰、金额可核对
ORDER-G-003	历史快照	商品和金额不受后续变更影响
ORDER-G-004	状态一致性	父子订单状态可正确汇总
ORDER-G-005	部分履约	支持多个履约单和部分发货
ORDER-G-006	售后关联	支持按明细申请售后
ORDER-G-007	数据隔离	商家只能访问授权订单
ORDER-G-008	幂等性	重复创建不产生重复订单
ORDER-G-009	可追踪性	全链路关联交易、支付和履约


二、核心订单模型
2.1 实体关系
交易单 Trade
用户一次提交的交易过程

父订单 Parent Order
用户整体购买视角

自营子订单
平台自营经营主体

商家子订单
第三方商家经营主体

订单明细
商品及购买数量快照

订单明细
商品及购买数量快照



履约单
按仓库和履约任务拆分，可多个

2.2 实体定义
实体	定义	主要职责
交易单	用户一次提交行为	交易过程标识
父订单	一次购买形成的整体订单	用户整体订单展示
子订单	按经营主体拆分的订单	经营主体交易管理
订单明细	购买商品和数量	商品、价格、数量快照
履约单	仓库执行交付任务	发货和履约跟踪
订单操作记录	订单操作历史	审计和问题追踪

2.3 父订单与子订单关系
父订单：
- 归属于消费者。
- 关联唯一交易编号。
- 汇总所有子订单金额。
- 管理整体订单展示和汇总状态。
- 关联统一支付信息（支付方式仍待决策）。
- 不直接承担具体仓库发货任务。
子订单：
- 必须归属于一个经营主体。
- 第三方商家子订单必须有 merchant_id。
- 平台自营子订单归属于平台自营经营主体。
- 管理商家维度的订单处理过程。
- 支持独立发货、售后和退款关联。
- 可以关联多个履约单。
订单明细：
- 记录商品、SKU、购买数量。
- 保存商品名称、规格、图片等历史快照。
- 保存成交价格和优惠分摊结果。
- 记录已发货数量、已签收数量、售后数量等业务汇总值。
2.4 经营主体拆分规则
示例：
商品	经营主体	店铺	金额
商品 A	平台自营	自营旗舰店	¥200
商品 B	商家 B	B 店铺	¥150
商品 C	商家 B	B 店铺	¥100
商品 D	商家 C	C 店铺	¥50

订单结果：
- 父订单：1 个。
- 自营子订单：1 个。
- 商家 B 子订单：1 个。
- 商家 C 子订单：1 个。
- 订单明细：4 条。
如果商家 B 的商品需要从两个仓库发货，仍然保持一个商家 B 子订单，由履约中心创建两个履约单。
2.5 订单快照规则
订单创建时必须保存：
- 商品 SPU 编号、SKU 编号。
- 商品名称和 SKU 规格。
- 商品图片引用。
- 商品经营主体。
- 店铺名称和商家信息快照。
- 成交单价和购买数量。
- 商品优惠、订单优惠分摊。
- 运费及运费分摊。
- 应付金额。
- 收货人、联系电话、收货地址快照。
- 下单时间及交易编号。
订单快照不能通过关联商品当前记录动态获取，否则商品改名、SKU 修改或商家迁移会破坏历史交易事实。

三、订单生命周期与状态机
订单中心最容易出问题的地方，就是把支付、发货、签收、售后全部塞进一个 order_status 字段。

本系统必须采用订单主状态 + 独立业务状态 + 履约数量汇总的设计。
3.1 订单主状态
建议父订单和子订单采用相同的主状态编码，但状态汇总规则不同。
状态	编码	含义
待支付	PENDING_PAYMENT	等待支付成功
待处理	PENDING_PROCESSING	已支付，等待经营主体处理
处理中	PROCESSING	正在准备发货
部分发货	PARTIALLY_SHIPPED	部分商品已发货
已发货	SHIPPED	全部应发货商品均已发出
部分完成	PARTIALLY_COMPLETED	部分商品已完成交付
已完成	COMPLETED	全部商品完成交付
关闭中	CLOSING	正在执行取消或关闭
已关闭	CLOSED	订单关闭完成

注意：订单主状态不直接表达退款完成。一个已完成订单仍可能处于售后处理中。
3.2 子订单状态机
#chatgpt-mermaid-_r_ar5_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(45, 45, 43);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_ar5_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_ar5_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_ar5_ .error-icon{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-_r_ar5_ .error-text{fill:rgb(45, 45, 43);stroke:rgb(45, 45, 43);}#chatgpt-mermaid-_r_ar5_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_ar5_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_ar5_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_ar5_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_ar5_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_ar5_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_ar5_ .marker{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_ar5_ .marker.cross{stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_ar5_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-_r_ar5_ p{margin:0;}#chatgpt-mermaid-_r_ar5_ defs [id$="-barbEnd"]{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_ar5_ g.stateGroup text{fill:rgb(79, 141, 247);stroke:none;font-size:10px;}#chatgpt-mermaid-_r_ar5_ g.stateGroup text{fill:rgb(45, 45, 43);stroke:none;font-size:10px;}#chatgpt-mermaid-_r_ar5_ g.stateGroup .state-title{font-weight:bolder;fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_ar5_ g.stateGroup rect{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);}#chatgpt-mermaid-_r_ar5_ g.stateGroup line{stroke:rgba(45, 45, 43, 0.494);stroke-width:1;}#chatgpt-mermaid-_r_ar5_ .transition{stroke:rgba(45, 45, 43, 0.494);stroke-width:1;fill:none;}#chatgpt-mermaid-_r_ar5_ .stateGroup .composit{fill:transparent;border-bottom:1px;}#chatgpt-mermaid-_r_ar5_ .stateGroup .alt-composit{fill:#e0e0e0;border-bottom:1px;}#chatgpt-mermaid-_r_ar5_ .state-note{stroke:rgb(204, 125, 94);fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-_r_ar5_ .state-note text{fill:rgb(45, 45, 43);stroke:none;font-size:10px;}#chatgpt-mermaid-_r_ar5_ .stateLabel .box{stroke:none;stroke-width:0;fill:rgb(243, 233, 227);opacity:0.5;}#chatgpt-mermaid-_r_ar5_ .edgeLabel .label rect{fill:rgb(243, 233, 227);opacity:0.5;}#chatgpt-mermaid-_r_ar5_ .edgeLabel{background-color:rgb(249, 249, 247);text-align:center;}#chatgpt-mermaid-_r_ar5_ .edgeLabel p{background-color:rgb(249, 249, 247);}#chatgpt-mermaid-_r_ar5_ .edgeLabel rect{opacity:0.5;background-color:rgb(249, 249, 247);fill:rgb(249, 249, 247);}#chatgpt-mermaid-_r_ar5_ .edgeLabel .label text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_ar5_ .label div .edgeLabel{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_ar5_ .stateLabel text{fill:rgb(45, 45, 43);font-size:10px;font-weight:bold;}#chatgpt-mermaid-_r_ar5_ .node circle.state-start{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_ar5_ .node .fork-join{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_ar5_ .node circle.state-end{fill:rgb(79, 141, 247);stroke:transparent;stroke-width:1.5;}#chatgpt-mermaid-_r_ar5_ .end-state-inner{fill:transparent;stroke-width:1.5;}#chatgpt-mermaid-_r_ar5_ .node rect{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_ar5_ .node polygon{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_ar5_ [id$="-barbEnd"]{fill:rgba(45, 45, 43, 0.494);}#chatgpt-mermaid-_r_ar5_ .statediagram-cluster rect{fill:rgb(243, 233, 227);stroke:rgb(79, 141, 247);stroke-width:1px;}#chatgpt-mermaid-_r_ar5_ .cluster-label,#chatgpt-mermaid-_r_ar5_ .nodeLabel{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_ar5_ .statediagram-cluster rect.outer{rx:5px;ry:5px;}#chatgpt-mermaid-_r_ar5_ .statediagram-state .divider{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-_r_ar5_ .statediagram-state .title-state{rx:5px;ry:5px;}#chatgpt-mermaid-_r_ar5_ .statediagram-cluster.statediagram-cluster .inner{fill:transparent;}#chatgpt-mermaid-_r_ar5_ .statediagram-cluster.statediagram-cluster-alt .inner{fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-_r_ar5_ .statediagram-cluster .inner{rx:0;ry:0;}#chatgpt-mermaid-_r_ar5_ .statediagram-state rect.basic{rx:5px;ry:5px;}#chatgpt-mermaid-_r_ar5_ .statediagram-state rect.divider{stroke-dasharray:10,10;fill:rgba(250, 250, 248, 0.96);}#chatgpt-mermaid-_r_ar5_ .note-edge{stroke-dasharray:5;}#chatgpt-mermaid-_r_ar5_ .statediagram-note rect{fill:rgba(250, 250, 248, 0.96);stroke:rgb(204, 125, 94);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-_r_ar5_ .statediagram-note rect{fill:rgba(250, 250, 248, 0.96);stroke:rgb(204, 125, 94);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-_r_ar5_ .statediagram-note text{fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_ar5_ .statediagram-note .nodeLabel{color:rgb(45, 45, 43);}#chatgpt-mermaid-_r_ar5_ .statediagram .edgeLabel{color:red;}#chatgpt-mermaid-_r_ar5_ [id$="-dependencyStart"],#chatgpt-mermaid-_r_ar5_ [id$="-dependencyEnd"]{fill:rgba(45, 45, 43, 0.494);stroke:rgba(45, 45, 43, 0.494);stroke-width:1;}#chatgpt-mermaid-_r_ar5_ .statediagramTitleText{text-anchor:middle;font-size:18px;fill:rgb(45, 45, 43);}#chatgpt-mermaid-_r_ar5_ [data-look="neo"].statediagram-cluster rect{fill:rgb(243, 233, 227);stroke:url(#chatgpt-mermaid-_r_ar5_-gradient);stroke-width:1;}#chatgpt-mermaid-_r_ar5_ [data-look="neo"].statediagram-cluster rect.outer{rx:5px;ry:5px;filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_ar5_ .node .neo-node{stroke:rgb(79, 141, 247);}#chatgpt-mermaid-_r_ar5_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_ar5_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_ar5_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_ar5_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_ar5_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_ar5_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_ar5_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_ar5_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_ar5_ [data-look="neo"].node .neo-line path{stroke:rgb(79, 141, 247);filter:none;}#chatgpt-mermaid-_r_ar5_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_ar5_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_ar5_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_ar5_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_ar5_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_ar5_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_ar5_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_ar5_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}PENDING_PAYMENTPENDING_PROCESSINGCLOSINGCLOSEDPROCESSINGPARTIALLY_SHIPPEDSHIPPEDPARTIALLY_COMPLETEDCOMPLETED支付成功用户取消或支付超时关闭完成商家或平台接单部分发货全部发货剩余商品全部发货部分签收全部完成交付剩余商品完成交付





状态转换必须由订单中心的领域服务统一控制，不允许前端直接提交目标状态。
3.3 父订单状态汇总
父订单状态主要根据子订单状态计算，而不是让消费者、商家或定时任务直接修改父订单状态。

建议汇总规则：
子订单状态组合	父订单状态
全部待支付	待支付
全部关闭	已关闭
部分关闭、其余待支付	按待支付与关闭混合规则汇总，建议增加部分关闭标识
全部已支付，均未处理	待处理
存在处理中，未发货	处理中
存在已发货，同时存在未发货	部分发货
全部已发货	已发货
部分子订单完成，其他仍履约中	部分完成
全部完成	已完成

建议增加父订单的 summary_status，用于用户端展示，并保留子订单原始状态，避免汇总过程丢失细节。

例如：
父订单 P001
  ├── 自营子订单：已完成
  ├── 商家 B 子订单：已发货
  └── 商家 C 子订单：处理中

父订单汇总状态：部分完成


父订单状态汇总必须是可重复执行的幂等操作。子订单发生有效状态变化时，触发父订单重新计算。
3.4 独立业务状态
建议订单数据至少区分以下状态维度：
状态维度	示例	权威模块
订单主状态	待支付、已完成、已关闭	订单中心
支付状态	未支付、部分支付、已支付、已退款	支付中心
履约状态	未分配、待拣货、部分发货、全部发货	履约中心
售后状态	无售后、处理中、部分退款、全部退款	售后中心
结算状态	未结算、待结算、部分结算、已结算	结算中心

订单中心可以保存其他状态的同步摘要，但不应以这些摘要替代支付、履约、售后、结算中心的权威记录。
3.5 订单完成条件
推荐采用以下规则：
- 订单全部应履约数量已经完成交付。
- 所有有效履约单达到成功完成状态。
- 不存在未解决的履约异常。
- 订单满足平台定义的确认收货或自动确认收货规则。
不能简单把“物流已发货”当作“订单已完成”。

自动确认收货时长、特殊商品交付规则和争议订单处理机制，仍需在业务规则阶段确认。

四、订单核心业务功能
4.1 订单创建
功能编号：ORDER-F-001

由交易中心调用订单中心创建订单。

创建过程：
1. 校验交易编号和交易创建状态。
2. 检查交易编号是否已创建过订单。
3. 校验经营主体和商品明细。
4. 校验金额汇总。
5. 校验库存预占关联信息。
6. 创建父订单。
7. 根据经营主体创建子订单。
8. 创建订单明细。
9. 创建订单操作记录。
10. 提交本地数据库事务。
11. 通过 Outbox 发布订单创建事件。
关键约束：
- 一个交易编号在当前设计下只能创建一个父订单。
- 一个父订单下的经营主体子订单必须归属明确。
- 一个商家子订单不能混入其他经营主体商品。
- 父订单金额必须与子订单金额汇总一致。
- 订单明细数量和金额必须与交易快照一致。
- 重复调用必须返回原订单创建结果。
订单中心不得因为交易中心重复请求而创建新的父订单。
4.2 订单查询
功能编号：ORDER-F-002

消费者端：
- 订单列表。
- 订单详情。
- 父订单及子订单关系。
- 商品明细。
- 支付摘要。
- 履约摘要。
- 售后摘要。
- 订单操作记录。
商家端：
- 本商家订单列表。
- 待处理订单。
- 待发货订单。
- 部分发货订单。
- 已完成订单。
- 订单明细及收货信息（仅业务履约所必需范围）。
平台管理端：
- 全平台订单查询。
- 自营订单查询。
- 指定商家订单查询。
- 订单异常查询。
- 订单状态变更记录。
4.3 订单取消
功能编号：ORDER-F-003

取消操作需要区分：
- 未支付取消。
- 已支付但尚未履约的取消申请。
- 已进入履约流程的取消申请。
- 部分商品取消。
- 售后申请导致的商品取消。
建议首期规则：
场景	处理方式
待支付	允许发起取消
已支付、未开始履约	进入取消申请及退款流程
已开始拣货	进入取消审核
已出库	不允许直接取消，走售后
部分商品已发货	未发货部分可按规则申请取消，已发货部分走售后

特别注意：用户取消已支付订单时，订单中心不能直接将订单改成关闭并认为退款完成。

必须协调：
1. 订单取消资格校验。
2. 履约中心检查是否已经出库。
3. 售后中心建立退款处理记录（适用时）。
4. 支付中心执行退款。
5. 库存中心处理未出库库存。
6. 订单中心根据结果更新订单状态。
4.4 订单超时关闭
功能编号：ORDER-F-004

待支付订单超过有效支付时间，可以进入关闭流程。

DEC-BIZ-006 已 `CONFIRMED`（非 CLOSED）：首期默认 30 分钟为可配置值，不硬编码；正式关闭仍待阶段 E 验收。

处理步骤：
1. 定时任务扫描到期订单。
2. 通过条件更新或任务领取机制取得关闭权。
3. 向支付中心核对支付结果。
4. 确认未支付后执行关闭。
5. 通知库存中心释放库存预占。
6. 确认资源处理结果。
7. 完成订单关闭。
8. 发布订单关闭事件。
不能仅根据 expire_time 到期就直接释放库存，因为支付成功回调可能正在并发处理中。
4.5 商家订单处理
功能编号：ORDER-F-005

商家端提供：
- 订单接收。
- 订单审核。
- 订单备注。
- 订单拒绝或异常上报。
- 发货进度查看。
- 售后处理入口。
商家端操作不得绕过平台规则。

例如，商家不能通过普通订单更新接口直接将订单从待处理修改成已完成。
4.6 部分履约支持
功能编号：ORDER-F-006

订单中心必须支持以下数量维度：
数量	含义
ordered_qty	下单数量
allocated_qty	已分配履约数量
shipped_qty	已发货数量
delivered_qty	已完成交付数量
aftersale_qty	已进入售后处理的数量
cancelled_qty	已取消数量

例如：

订单明细购买 5 件商品：
- 仓库 A 发货 2 件。
- 仓库 B 发货 2 件。
- 剩余 1 件因缺货取消。
订单明细最终应该能反映：
字段	数量
下单数量	5
已分配履约	4
已发货	4
已取消	1

数量之间必须有明确的业务约束，不能仅靠更新一个 order_status 判断发货是否完成。

推荐维护数量汇总，并通过履约事件或履约明细进行校准。订单中心不应直接维护履约中心的权威发货记录。
4.7 订单售后关联
功能编号：ORDER-F-007

订单中心负责提供售后关联信息：
- 父订单编号。
- 子订单编号。
- 订单明细编号。
- 原购买数量。
- 已申请售后数量。
- 已退款金额摘要。
- 商品经营主体。
- 原支付关联编号。
售后申请及审核流程归属售后中心。

订单中心只接收售后事件，更新订单展示摘要，不直接执行退款。

五、订单金额模型
5.1 金额结构
订单必须保留商品金额、优惠金额、运费和最终应付金额的完整关系。

建议：
\[
订单应付金额 =
商品总金额 + 运费 - 商品优惠 - 订单优惠
\]

所有金额使用整数分（CNY），禁止使用浮点数。
5.2 父子订单金额关系
示例：
金额项目	父订单	自营子订单	商家 B 子订单
商品金额	45000	20000	25000
商品优惠	3000	1000	2000
订单优惠	2000	1000	1000
运费	1300	500	800
应付金额	41300	18500	22800

必须满足：
\[
父订单应付金额 = \sum 子订单应付金额
\]

父订单和子订单金额都必须保存下单时的历史快照。
5.3 优惠分摊
优惠至少分为：
- 平台承担优惠。
- 商家承担优惠。
- 商品级优惠。
- 店铺级优惠。
- 跨店满减。
- 优惠券抵扣。
- 促销活动优惠。
建议新增优惠分摊明细表，记录每一项优惠的：
- 优惠来源。
- 优惠规则编号。
- 承担方。
- 原始优惠金额。
- 分摊金额。
- 关联订单明细。
- 分摊算法版本。
优惠分摊必须满足：
\[
优惠总额 = \sum 各明细分摊金额
\]

遇到无法整除的金额，必须有统一的尾差分配规则，例如按明细金额比例分配，最后一条明细承担计算尾差。

这对后续部分退款和商家结算非常重要。
5.4 退款金额约束
订单中心不决定退款，但必须保证原订单金额能够被准确追溯。

建议约束：
\[
累计退款金额 \leq 原订单实付金额
\]

按明细约束：
\[
累计退款数量 \leq 原订单购买数量
\]

如果存在优惠分摊、运费退款、部分退货等情况，退款金额必须由售后和支付中心共同核算，不能简单使用商品原价乘以退货数量。

六、订单数据库模型
以下为逻辑模型，最终 DDL、索引、唯一约束及分库策略应在数据库设计阶段统一确定。
6.1 核心表清单
表名	用途	数据权威
order_parent	父订单主表	订单中心
order_sub	子订单主表	订单中心
order_item	订单商品明细	订单中心
order_discount_allocation	优惠分摊明细	订单中心
order_address_snapshot	收货地址快照	订单中心
order_fulfillment_summary	履约数量摘要	订单中心的投影数据
order_aftersale_summary	售后摘要	订单中心的投影数据
order_operation_log	订单操作记录	订单中心
order_outbox_event	订单事件发件箱	订单中心

6.2 order_parent：父订单主表
字段	类型建议	说明
id	BIGINT	主键
parent_order_no	VARCHAR(64)	父订单编号，唯一
trade_no	VARCHAR(64)	来源交易编号，唯一
user_id	BIGINT	用户编号
order_status	VARCHAR(32)	父订单汇总状态
payment_status_snapshot	VARCHAR(32)	支付状态摘要
fulfillment_status_snapshot	VARCHAR(32)	履约状态摘要
aftersale_status_snapshot	VARCHAR(32)	售后状态摘要
total_product_amount	BIGINT	商品总金额
total_discount_amount	BIGINT	优惠总金额
total_freight_amount	BIGINT	运费
payable_amount	BIGINT	应付金额
currency	VARCHAR(8)	币种
receiver_name	VARCHAR(128)	收货人快照
receiver_phone_encrypted	VARCHAR(255)	加密联系电话
receiver_address	VARCHAR(1000)	地址快照
expire_time	DATETIME	支付截止时间
paid_at	DATETIME	支付时间摘要
completed_at	DATETIME	完成时间
closed_at	DATETIME	关闭时间
created_at	DATETIME	创建时间
updated_at	DATETIME	更新时间

6.3 order_sub：子订单主表
字段	类型建议	说明
id	BIGINT	主键
sub_order_no	VARCHAR(64)	子订单编号，唯一
parent_order_no	VARCHAR(64)	父订单编号
business_entity_id	BIGINT	经营主体编号
business_entity_type	VARCHAR(32)	自营 / 商家
merchant_id	BIGINT	商家编号
shop_id	BIGINT	店铺编号
order_status	VARCHAR(32)	子订单状态
total_product_amount	BIGINT	商品金额
total_discount_amount	BIGINT	优惠金额
total_freight_amount	BIGINT	运费
payable_amount	BIGINT	应付金额
payment_status_snapshot	VARCHAR(32)	支付摘要
fulfillment_status_snapshot	VARCHAR(32)	履约摘要
aftersale_status_snapshot	VARCHAR(32)	售后摘要
ordered_at	DATETIME	下单时间
paid_at	DATETIME	支付时间
completed_at	DATETIME	完成时间
closed_at	DATETIME	关闭时间

注意：平台自营子订单的 merchant_id 可以为空，但 business_entity_id 必须有值。不要为了让商家编号非空而虚构一个平台商家。
6.4 order_item：订单明细表
字段	类型建议	说明
id	BIGINT	主键
order_item_no	VARCHAR(64)	明细编号
sub_order_no	VARCHAR(64)	子订单编号
business_entity_id	BIGINT	经营主体快照
product_id	BIGINT	商品编号
sku_id	BIGINT	SKU 编号
product_name_snapshot	VARCHAR(255)	商品名称
sku_spec_snapshot	JSON	规格快照
image_url_snapshot	VARCHAR(1000)	图片引用快照
ordered_qty	INT	下单数量
allocated_qty	INT	已分配数量
shipped_qty	INT	已发货数量
delivered_qty	INT	已交付数量
cancelled_qty	INT	已取消数量
aftersale_qty	INT	售后数量摘要
unit_price	BIGINT	成交单价
product_discount_amount	BIGINT	商品优惠
order_discount_amount	BIGINT	订单优惠分摊
freight_amount	BIGINT	运费分摊
payable_amount	BIGINT	明细应付金额

数量校验规则：
- 所有数量不得为负数。
- 已分配数量不得超过可履约数量。
- 已发货数量不得超过已分配数量。
- 已交付数量不得超过已发货数量。
- 已取消数量不得超过允许取消数量。
- 售后数量不能简单与已发货数量相加，因为售后申请、退货和换货可能具有不同业务阶段。
6.5 其他表的设计要点
order_discount_allocation

记录优惠承担方、优惠来源、关联明细和分摊金额。

order_address_snapshot

如果父订单和子订单共用同一收货地址，可以在父订单保存地址快照，子订单引用地址快照编号；如允许商家独立配送地址，则必须支持子订单级地址快照。

order_fulfillment_summary

保存履约中心事件同步得到的数量及状态摘要，不作为履约事实的权威存储。

order_aftersale_summary

保存售后中心同步的售后状态摘要，不作为退款记录的权威存储。

order_operation_log

记录用户取消、商家接单、平台介入、超时关闭、状态变更等操作。

order_outbox_event

与订单业务事务在同一数据库事务中写入，保障订单事件可靠发布。

七、订单中心 API 设计
建议接口按消费者端、商家端、平台管理端和内部服务端划分。
7.1 内部订单创建接口
POST /internal/v1/orders

调用方：交易中心。

核心请求：
{
  "tradeNo": "T20261210000001",
  "userId": 10001,
  "parentOrder": {
    "payableAmount": 41300,
    "currency": "CNY"
  },
  "subOrders": [
    {
      "businessEntityId": 1,
      "businessEntityType": "PLATFORM_SELF",
      "payableAmount": 18500,
      "items": [
        {
          "skuId": 10001,
          "quantity": 1,
          "unitPrice": 20000
        }
      ]
    },
    {
      "businessEntityId": 20001,
      "businessEntityType": "MERCHANT",
      "merchantId": 20001,
      "payableAmount": 22800,
      "items": [
        {
          "skuId": 20001,
          "quantity": 1,
          "unitPrice": 25000
        }
      ]
    }
  ]
}


以上为结构示意。正式接口还必须包含价格快照、优惠分摊、运费、库存预占编号、收货地址快照和请求幂等信息。

返回：
{
  "parentOrderNo": "P20261210000001",
  "orderStatus": "PENDING_PAYMENT",
  "subOrders": [
    {
      "subOrderNo": "S20261210000001",
      "businessEntityType": "PLATFORM_SELF"
    },
    {
      "subOrderNo": "S20261210000002",
      "businessEntityType": "MERCHANT"
    }
  ]
}


7.2 消费者订单查询
方法	路径	说明
GET	/api/v1/orders	订单列表
GET	/api/v1/orders/{parentOrderNo}	父订单详情
GET	/api/v1/orders/{parentOrderNo}/sub-orders	子订单列表
POST	/api/v1/orders/{parentOrderNo}/cancel	取消订单
POST	/api/v1/orders/{parentOrderNo}/confirm-receipt	确认收货

7.3 商家订单接口
方法	路径	说明
GET	/merchant/v1/orders	商家订单列表
GET	/merchant/v1/orders/{subOrderNo}	子订单详情
POST	/merchant/v1/orders/{subOrderNo}/accept	接单
POST	/merchant/v1/orders/{subOrderNo}/reject	拒绝或异常上报
POST	/merchant/v1/orders/{subOrderNo}/remark	商家备注

商家接口必须从当前登录身份解析 merchantId 和授权经营主体范围，不允许信任前端传入的 merchantId。
7.4 内部事件消费接口
订单中心需要接收：
- 支付成功事件。
- 支付失败或支付关闭事件。
- 履约单创建事件。
- 商品出库事件。
- 物流签收事件。
- 售后申请事件。
- 退款成功事件。
每个事件必须经过来源校验、幂等校验、状态合法性校验后才能更新订单摘要。

八、跨中心协作与事件设计
8.1 订单中心发布事件
事件编号	事件	触发时机	主要消费者
ORDER-EVT-001	OrderCreated	订单创建成功	交易中心、履约中心
ORDER-EVT-002	OrderPaid	收到并确认支付成功事实	履约中心
ORDER-EVT-003	OrderCancelled	订单取消完成	库存中心、交易中心
ORDER-EVT-004	OrderClosed	订单关闭完成	库存中心、交易中心
ORDER-EVT-005	OrderProcessing	订单进入处理阶段	商家工作台
ORDER-EVT-006	OrderShipped	订单全部发货	消费者通知
ORDER-EVT-007	OrderCompleted	订单全部完成交付	结算中心
ORDER-EVT-008	OrderAftersaleUpdated	售后摘要变化	消费者订单查询

8.2 消费事件
事件	来源	订单中心处理
PaymentSucceeded	支付中心	更新支付摘要，推动订单状态
PaymentClosed	支付中心	校验是否可以关闭
FulfillmentCreated	履约中心	更新已分配履约数量摘要
ShipmentDispatched	履约中心	更新已发货数量
ShipmentDelivered	履约中心	更新已交付数量
AftersaleCreated	售后中心	更新售后摘要
RefundSucceeded	支付中心	更新退款摘要，必要时同步售后中心事实

8.3 事件可靠性
所有订单事件采用 Outbox 模式。

必须满足：
1. 订单数据和事件记录在同一事务中提交。
2. 事件发布失败可重试。
3. 消费端按 eventId 幂等。
4. 同一订单的重要状态变更需要有版本号。
5. 事件乱序时不能盲目覆盖新状态。
6. 消费失败进入重试或死信处理。
7. 事件必须代表已发生的业务事实。
建议事件增加：
{
  "eventId": "EVT_ORDER_001",
  "eventType": "OrderPaid",
  "eventVersion": 1,
  "aggregateType": "SUB_ORDER",
  "aggregateId": "S20261210000001",
  "aggregateVersion": 3,
  "occurredAt": "2026-12-10T14:00:00+08:00",
  "traceId": "TRACE_xxx",
  "payload": {
    "parentOrderNo": "P20261210000001",
    "subOrderNo": "S20261210000001"
  }
}


aggregateVersion 用于识别同一订单聚合根的事件版本。消费者可以保存最后处理版本，拒绝旧版本覆盖新状态。

九、并发、异常与安全控制
9.1 核心并发问题
场景	解决方案
重复创建订单	trade_no 唯一约束
用户重复取消	取消幂等键
支付成功与超时关闭并发	支付状态核验 + 订单状态条件更新
两个商家操作同一子订单	乐观锁或条件更新
多履约单同时发货	数量原子校验
多事件乱序消费	aggregateVersion
多个节点扫描超时订单	任务领取机制
售后与确认收货并发	售后资格和订单状态联合校验

9.2 支付与关闭竞争
这是必须重点测试的场景。

例如：
1. 用户支付请求已经被支付渠道成功受理。
2. 订单超时任务同时准备关闭订单。
3. 支付成功回调尚未到达订单中心。
4. 超时任务试图释放库存。
不能仅凭本地支付摘要仍然是未支付就认定用户没有付款。

建议采用以下处理：
- 订单中心进入关闭处理中。
- 先向支付中心查询支付单权威状态。
- 如果支付成功，禁止按未支付订单直接关闭。
- 如果支付结果未知，保持处理中并安排重试。
- 只有确认未支付且满足关闭条件后，才能完成关闭及库存释放。
- 如果支付成功与关闭操作已经形成冲突，进入支付、订单、库存协同的异常恢复流程。
9.3 数量并发控制
履约中心发货事件到达后，订单中心更新明细数量时，必须使用条件更新或乐观锁。

逻辑约束：
\[
0 \leq delivered\_qty \leq shipped\_qty \leq allocated\_qty
\]

数量汇总不能仅依赖事件累计，因为重复事件、乱序事件和部分履约都会造成统计偏差。建议同时保存履约单编号及明细级关联记录，以便定期从履约中心核对。
9.4 数据权限
消费者：
- 只能查询自己的父订单及子订单。
- 不能修改订单经营主体归属。
商家：
- 只能查询授权经营主体对应的子订单。
- 不得查看其他商家的商品成本、订单数据和结算数据。
- 只访问履约所需的消费者信息。
平台：
- 按岗位和数据范围控制订单查询。
- 平台自营经营人员不能因此自动获得所有商家财务权限。
- 人工修改订单状态必须记录原因和操作者。

十、性能、可观测性与运维要求
以下指标作为首期建议目标，最终需要压测确认。
指标	建议目标
订单列表 P95	≤ 300ms
订单详情 P95	≤ 300ms
内部订单创建 P95	≤ 500ms（不含上游服务耗时）
订单创建幂等性	不重复创建
状态事件消费延迟	正常负载下 ≤ 5 秒
超时订单扫描	支持分批扫描
事件失败恢复	可重试、可告警
历史订单追踪	可根据交易号和订单号追溯

订单中心需要提供以下监控：
- 订单创建成功率。
- 订单创建耗时。
- 父子订单金额不一致数量。
- 订单状态转换异常次数。
- 支付成功但订单未更新数量。
- 订单关闭失败数量。
- 履约数量与订单数量不一致数量。
- Outbox 积压数量。
- 事件消费失败数量。
- 商家越权访问拦截次数。

十一、验收用例
编号	测试场景	预期结果
ORDER-AT-001	单一自营商品下单	创建一个自营子订单
ORDER-AT-002	单一商家商品下单	创建对应商家子订单
ORDER-AT-003	多商家混合下单	按经营主体生成多个子订单
ORDER-AT-004	重复提交订单创建	返回原订单结果
ORDER-AT-005	父子订单金额核对	金额完全一致
ORDER-AT-006	商品下单后改名	历史订单仍显示原名称
ORDER-AT-007	同一子订单多个仓库发货	创建多个履约任务，保留一个子订单
ORDER-AT-008	部分发货	订单数量正确汇总
ORDER-AT-009	部分签收	父子订单状态正确汇总
ORDER-AT-010	支付成功回调重复	不重复改变业务状态
ORDER-AT-011	支付与取消并发	不发生错误关闭
ORDER-AT-012	订单超时关闭	正确核验支付并释放库存
ORDER-AT-013	部分退款	不错误地将整个父订单设为全部退款
ORDER-AT-014	商家访问其他商家订单	拒绝访问
ORDER-AT-015	事件重复消费	不重复累计履约数量
ORDER-AT-016	事件乱序到达	不覆盖更新的订单状态
ORDER-AT-017	订单操作审计	操作人、原因、前后状态完整
ORDER-AT-018	父订单状态重算	与全部子订单状态一致

十二、订单中心待确认决策
编号	决策事项	推荐方案	状态
DEC-ORDER-001	订单层级	交易单 + 父订单 + 经营主体子订单	待确认
DEC-ORDER-002	子订单拆分依据	经营主体	待确认
DEC-ORDER-003	父订单状态	根据子订单汇总	待确认
DEC-ORDER-004	订单完成条件	全部商品完成交付	待确认
DEC-ORDER-005	取消规则	按支付、履约阶段分别处理	待确认
DEC-ORDER-006	超时关闭时间	首期默认 30 分钟可配置（DEC-BIZ-006 `CONFIRMED`，非 CLOSED）	待正式关闭/验收
DEC-ORDER-007	部分履约	支持多个履约单	待确认
DEC-ORDER-008	订单快照	商品、价格、地址等完整快照	待确认
DEC-ORDER-009	状态模型	主状态与支付、履约、售后状态分离	待确认
DEC-ORDER-010	商家订单权限	经营主体数据隔离	待确认


十三、ORDER-001 文档验收与完成状态
ORDER-001 V1.0
设计草案完成


设计内容	完成情况
父订单、子订单模型	已覆盖
经营主体拆单规则	已覆盖
商品和金额快照	已覆盖
父子订单状态机	已覆盖
部分履约数量模型	已覆盖
取消与超时关闭	已覆盖
数据库逻辑模型	已覆盖
API 接口	已覆盖
事件及幂等机制	已覆盖
验收测试	已覆盖
正式决策冻结	待确认


当前结论： 设计内容完成，尚未进行跨文档一致性审查、正式决策冻结及数据库 DDL 实施。

十四、下一阶段：INVENTORY-001 库存中心 PRD
接下来进入库存中心。它是整个交易履约系统中并发风险最高的核心模块之一。

重点解决以下问题：
1. 平台自营库存与第三方商家库存如何隔离。
2. 库存所有权和仓库物理位置如何分离。
3. 可售库存、预占库存、实物库存如何计算。
4. 多 SKU 批量预占如何保证原子性。
5. 高并发抢购如何防止超卖。
6. 支付成功后如何确认销售库存扣减。
7. 订单取消、支付超时如何释放库存。
8. 多仓库库存如何分配。
9. 退货入库、残次品、锁定库存如何管理。
10. 库存流水、幂等、对账和异常修复如何实现。
尤其要重点设计这个模型：
\[
可售库存 = 销售账本总量 - 已预占库存 - 已支付待出库占用 - 锁定/不可售库存
即：available = total - reserved - allocated - locked
\]

同时明确：支付成功只把预占转为已支付待出库占用（`reserved -q，allocated +q`），销售账本总量不变；仓库实际出库才 `total -q`，物理账本同步减少。支付确认不等于仓库实际出库，实际出库必须由履约中心的仓库操作记录确认。

**修订记录（2026-12-10，依据 `INVENTORY-DOC-SYNC-001`）**：修订前公式为“可售库存 = 实物库存 - 已预占库存 - 不可售库存”，缺少 `allocated` 且把“实物库存”与销售账本混用；修订后采用 `available = total - reserved - allocated - locked`，字段语义以库存中心销售账本为准。订单中心不持有库存数量权威数据。

**交叉引用（阶段 E 补齐）**：本公式与 [DEC-INV-107 库存确认时机](../02-业务总体设计/DEC-INV-DECISIONS.md)（`reserved -q、allocated +q`、`total` 不变）、[DEC-INV-108 实物库存账本](../02-业务总体设计/DEC-INV-DECISIONS.md)（单一权威账本 + 只读物理投影）及 PREM-001 一致；支付确认不等于仓库实际出库。

下一步文档：INVENTORY-001-库存中心PRD.md。

