# references-and-assets Change Ledger

## Purpose

记录 references-and-assets 的变更。

## Outline

| Date | Change ID | Section | Change Type | Summary | Status |
|---|---|---|---|---|---|
| 2026-12-22 | [CR-20261222-118](../entries/2026/2026-12/CR-20261222-118-case-preflight.md) | 预检使用说明 | added | 说明独立业务分支和只读输入 | applied |
| 2026-12-22 | [CR-20261222-117](../entries/2026/2026-12/CR-20261222-117-partial-readings.md) | 缺项说明 | fixed | 说明未读值、不符与错配的不同处置 | applied |
| 2026-12-22 | [CR-20261222-251](../entries/2026/2026-12/CR-20261222-251-evidence-query.md) | EA-08 原件查询 | fixed | 核验项目报告及执行计划 | applied |
| 2026-12-12 | CR-20261212-249 | references/case-session.md、scripts/ui_test_suite.py、scripts/ui_test_core | changed | 功能用例接收、恢复和执行证据 | applied |


| Date | Change ID | Section | Change Type | Summary | Status |
|---|---|---|---|---|---|
| 2026-12-22 | CR-20261222-839 | references-and-assets | changed | 允许双路线按同版计划直接绑定原生断言 | applied |

## Detailed Records

### CR-20261222-118 - 预检使用说明

- **Section changed**　references/case-delivery.md
- **Before**　只有封存后才能回查逐项绑定。
- **After**　说明独立业务分支和只读输入。
- **Why**　宿主需在运行目录创建前识别错配。
- **Impact**　保留原查询和交付约定。
- **Validation**　离线预检与回归 77 项、11 个子测试通过。
- **Detail record**　[CR-20261222-118](../entries/2026/2026-12/CR-20261222-118-case-preflight.md)

### CR-20261222-117 - 缺项说明

- **Section changed**　references/case-delivery.md
- **Before**　只提示核对状态。
- **After**　说明未读值、不符与错配的不同处置。
- **Why**　UI-TEST #117 Q4 要求逐项保留可核实的结果。
- **Impact**　沿用同版计划和原结果字段。
- **Validation**　以本地三项读值样本和错配反例核对。
- **Detail record**　[CR-20261222-117](../entries/2026/2026-12/CR-20261222-117-partial-readings.md)

### CR-20261212-249 - 功能用例接收、恢复和执行证据

- Section changed: references/case-session.md、scripts/ui_test_suite.py、scripts/ui_test_core
- Before: 仓库中只有部分运行时，旧 Packet 无法直接读取功能用例。
- After: 隔离计划和执行许可，按每个独立结果核实归属、值和来源。跨尝试保留任务级操作与封存回执，复用已有发布器。
- Why: 让当前范围及实际结果可核对。
- Impact: 既有证据按来源版本解释。
- Validation: tests/test_execution_bridge.py 和 tests/test_case_session.py 通过，真实只读稳定性单列。
- Detail record: [CR-20261212-249](../entries/2026/2026-12/CR-20261212-249-case-execution.md)

### CR-20261222-839 - 允许双路线按同版计划直接绑定原生断言

- Section changed: SKILL.md, scripts/case_readback.cjs, tests/test_case_readback.cjs, references/case-delivery.md, references/field-readback.md
- Before: 8aef898
- After: 复用计划、版本、选区和动态值校验。显式 native 仅返回逐项元数据，不需字段定位。省略该选项时保留原有检查。实际读值由宿主原生断言提供。
- Why: #117 与 #172 使用同一交付入口
- Impact: ui-test 的探索交接
- Validation: Node 七项含旧版隔离浏览器两项通过。以两条真实读值回核相同计划元数据，未追加操作。
- Detail record: [CR-20261222-839](../entries/2026/2026-12/CR-20261222-839-integration.md)
