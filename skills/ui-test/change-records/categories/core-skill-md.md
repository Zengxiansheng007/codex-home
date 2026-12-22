# core-skill-md Change Ledger

## Purpose

记录 core-skill-md 的变更。

## Outline

| Date | Change ID | Section | Change Type | Summary | Status |
|---|---|---|---|---|---|
| 2026-12-12 | CR-20261212-249 | SKILL.md | changed | 功能用例接收、恢复和执行证据 | applied |


| Date | Change ID | Section | Change Type | Summary | Status |
|---|---|---|---|---|---|
| 2026-12-22 | CR-20261222-839 | core-skill-md | changed | 允许双路线按同版计划直接绑定原生断言 | applied |

## Detailed Records

### CR-20261212-249 - 功能用例接收、恢复和执行证据

- Section changed: SKILL.md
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
