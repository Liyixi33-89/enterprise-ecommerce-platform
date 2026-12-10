# 库存状态机（INVENTORY-STATE-MACHINE）

状态：规划中（尚未编写）。依赖：INVENTORY-001。

计划内容：
- 库存余额字段 `total / available / reserved / allocated / locked / sold` 的定义与不变量。
- 预占、支付确认、出库、释放、冻结/解冻、盘亏、退货入库的原子转换表。
- 预占记录数量守恒：`reserved + allocated + shipped + released = original`。
- 每次变更的幂等键、流水与受影响行数检查。

红线：支付确认只做 `reserved→allocated`，出库才 `allocated→shipped` 且 `total-q`；禁止双扣。
