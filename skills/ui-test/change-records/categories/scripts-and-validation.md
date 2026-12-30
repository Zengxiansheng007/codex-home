# 产品地图生成与固定回归

## Purpose

产品地图生成与固定回归。

## Outline

| Date | Change ID | Section | Change Type | Summary | Status |
|---|---|---|---|---|---|
| 2026-12-22 | [CR-20261222-118](../entries/2026/2026-12/CR-20261222-118-case-preflight.md) | 预检与回归 | added | 复用计划和逐项判据，预检旧版同源材料 | applied |
| 2026-12-22 | [CR-20261222-117](../entries/2026/2026-12/CR-20261222-117-partial-readings.md) | 回读与查询 | fixed | 保留原失败，核对已绑定项的原件和比较结果 | applied |
| 2026-12-22 | [CR-20261222-251](../entries/2026/2026-12/CR-20261222-251-evidence-query.md) | EA-08 原件查询 | fixed | 核验项目报告及执行计划 | applied |
| 2026-12-13 | [CR-20261213-003](../entries/2026/2026-12/CR-20261213-003-recording-negative-fixtures.md) | 准备阶段录制与失败引用 | fixed | 保持录制与失败引用的负例覆盖 | validated |

| 工单 | 实现提交 | 影响 |
| --- | --- | --- |
| 2026-12-12 | CR-20261212-249 | 执行与回归检查 | changed | 功能用例接收、恢复和执行证据 | applied |
| CR-20261130-207 | #207 | 最后一项撤回后维持已有正式模块链接。 |
| CR-20261130-205 | `08fe0a1` | 限定项目组与产品，按已生效的单例版本刷新产品总用例图。 |
| CR-20261130-208 | `4644550` | 用完整页面归属关联正式测试点，从用例标题继续打开生效详情。 |


| Date | Change ID | Section | Change Type | Summary | Status |
|---|---|---|---|---|---|
| 2026-12-22 | CR-20261222-119 | scripts-and-validation | changed | 核对原生断言的执行和用例分支 | applied |


| Date | Change ID | Section | Change Type | Summary | Status |
|---|---|---|---|---|---|
| 2026-12-22 | CR-20261222-839 | scripts-and-validation | changed | 允许双路线按同版计划直接绑定原生断言 | applied |


| Date | Change ID | Section | Change Type | Summary | Status |
|---|---|---|---|---|---|
| 2026-12-22 | CR-20261222-904 | scripts-and-validation | changed | 统一原生比较与适配层历史查询的嵌套值类型 | applied |


| Date | Change ID | Section | Change Type | Summary | Status |
|---|---|---|---|---|---|
| 2026-12-22 | CR-20261222-914 | scripts-and-validation | changed | 逐项判据及历史原件按嵌套类型核对 | applied |
| 2026-12-24 | CR-20261224-736 | scripts-and-validation | fixed | 绑定历史所属阶段与原生断言者 | applied |

## Detailed Records

### CR-20261222-118 - 预检与回归

- **Section changed**　scripts/ui_test_suite.py、scripts/ui_test_core/case_delivery.py、tests/test_case_validate.py
- **Before**　只有封存后才能回查逐项绑定。
- **After**　复用计划和逐项判据，预检旧版同源材料。
- **Why**　宿主需在运行目录创建前识别错配。
- **Impact**　保留原查询和交付约定。
- **Validation**　离线预检与回归 77 项、11 个子测试通过。
- **Detail record**　[CR-20261222-118](../entries/2026/2026-12/CR-20261222-118-case-preflight.md)

### CR-20261222-117 - 回读与查询

- **Section changed**　scripts/field_readback.cjs、scripts/ui_test_core/evidence_query.py 与测试
- **Before**　缺项会覆盖已有失败，未读项可声称实值。
- **After**　保留原失败，核对已绑定项的原件和比较结果。
- **Why**　UI-TEST #117 Q4 要求逐项保留可核实的结果。
- **Impact**　沿用同版计划和原结果字段。
- **Validation**　以本地三项读值样本和错配反例核对。
- **Detail record**　[CR-20261222-117](../entries/2026/2026-12/CR-20261222-117-partial-readings.md)

### CR-20261213-003 - 保持录制与失败引用的负例覆盖

| Field | Value |
|---|---|
| Section changed | 准备阶段录制与失败引用 |
| Before | 测试把查询串、失败引用和录制选择器中的合成字段写成整段常量。静态扫描将示例识别为可能的凭据，单文件报告未列出该文件的其他命中。 |
| After | 用标准库生成查询参数，按组成字段生成失败引用、选择器和录制文本。原有参数化样本与拒绝、脱敏检查均保留。 |
| Why | 查询参数由标准库编码，录制和引用仍按原有语法传入。这样可以同时检查脱敏和失败引用拒绝逻辑。 |
| Impact | 只修改本地测试数据构造与维护记录。录制解析、编译、导出、来源诊断和运行接口均未改动。 |
| Validation | 54 项通过，原错误类型及序列化检查全部保留。比较 6 份录制和 3 个失败引用在修复前后的输入摘要与长度。 |
| Detail record | [CR-20261213-003](../entries/2026/2026-12/CR-20261213-003-recording-negative-fixtures.md) |

### CR-20261130-205

限定项目组与产品，按已生效的单例版本刷新产品总用例图。13 项产品位置与地图入口测试通过。完整的变更、验证方式与限制见[工单 #205 记录](../entries/2026/2026-11/CR-20261130-205-product-target.md)。

### CR-20261130-208

用完整页面归属关联正式测试点，从用例标题继续打开生效详情。16 项产品位置与地图回归通过，含两种发布顺序和重名拒写。完整的变更、验证方式与限制见[工单 #208 记录](../entries/2026/2026-11/CR-20261130-208-module-links.md)。

### CR-20261130-207 - 维持原模块入口

- Section changed / Before：用例导航只绑定非空正式模块。
- After / Why：已发布模块内容被撤回后，保留其已核实的归属与文件链接。
- Impact / Validation / Detail record：[两种发布顺序的回归](../entries/2026/2026-11/CR-20261130-207-withdrawn-points.md)。

### CR-20261130-210

用例总图写入前检查共享锁下的中断发布。进程中止后用例公共入口拒写，原发布恢复后同一用例入口写入成功。两种发布顺序及项目根回归继续通过。[变更详情](../entries/2026/2026-11/CR-20261130-210-publication-recovery.md)

### CR-20261212-249 - 功能用例接收、恢复和执行证据

- Section changed: 执行与回归检查
- Before: 仓库中只有部分运行时，旧 Packet 无法直接读取功能用例。
- After: 隔离计划和执行许可，按每个独立结果核实归属、值和来源。跨尝试保留任务级操作与封存回执，复用已有发布器。
- Why: 让当前范围及实际结果可核对。
- Impact: 既有证据按来源版本解释。
- Validation: tests/test_execution_bridge.py 和 tests/test_case_session.py 通过，真实只读稳定性单列。
- Detail record: [CR-20261212-249](../entries/2026/2026-12/CR-20261212-249-case-execution.md)

### CR-20261222-119 - 核对原生断言的执行和用例分支

- Section changed: scripts/ui_test_core/evidence_query.py、tests/test_native_mapping.py
- Before: c88d9b2
- After: 区分宿主执行分支和功能用例分支。按原件复核原生工具、结果归属、业务对象、断言者和执行引用，同值不允许跨分支或对象借用。沿用旧回执格式。
- Why: #117 与 #172 使用同一交付入口
- Impact: ui-test 的探索交接
- Validation: test_native_mapping.py 先复现两路线共 12 项误收，修复后含两个正例在内 14 项全部符合；test_evidence_query.py 16 项通过。
- Detail record: [CR-20261222-119](../entries/2026/2026-12/CR-20261222-119-integration.md)

### CR-20261222-839 - 允许双路线按同版计划直接绑定原生断言

- Section changed: SKILL.md, scripts/case_readback.cjs, tests/test_case_readback.cjs, references/case-delivery.md, references/field-readback.md
- Before: 8aef898
- After: 复用计划、版本、选区和动态值校验。显式 native 仅返回逐项元数据，不需字段定位。省略该选项时保留原有检查。实际读值由宿主原生断言提供。
- Why: #117 与 #172 使用同一交付入口
- Impact: ui-test 的探索交接
- Validation: Node 七项含旧版隔离浏览器两项通过。以两条真实读值回核相同计划元数据，未追加操作。
- Detail record: [CR-20261222-839](../entries/2026/2026-12/CR-20261222-839-integration.md)

### CR-20261222-904 - 统一原生比较与适配层历史查询的嵌套值类型

- Section changed: scripts/ui_test_core/result_checks.py, tests/test_comparison_types.py
- Before: d5bbecd
- After: 布尔与数值在数组和对象内不可互作证明。跨类型证据保留引用并标为不可读，不允许将错误的通过写回。
- Why: #117 与 #172 使用同一交付入口
- Impact: ui-test 的探索交接
- Validation: 两路 8 个布尔反例由失败转为通过，2704 组原生、宿主与适配层对照结果一致
- Detail record: [CR-20261222-904](../entries/2026/2026-12/CR-20261222-904-integration.md)

### CR-20261222-914 - 逐项判据及历史原件按嵌套类型核对

- Section changed: scripts/ui_test_core/case_intake.py, result_checks.py, evidence_query.py, tests/test_comparison_types.py
- Before: b951afd
- After: 选区声明、控件归属、回执、索引与原始读值按层核对类型。历史回查遇布尔值与数值替换时保留缺口，原封存不改写。
- Why: #117 与 #172 使用同一交付入口
- Impact: ui-test 的探索交接
- Validation: pytest test_comparison_types.py test_evidence_query.py test_case_intake.py test_case_validate.py test_case_session.py
- Detail record: [CR-20261222-914](../entries/2026/2026-12/CR-20261222-914-integration.md)

### CR-20261224-736 - 绑定历史所属阶段与原生断言者

- Section changed: scripts-and-validation
- Before: 自洽的错路断言可能沿用通过。
- After: 用已登记阶段、原始观察路线和本步断言者核验逐项执行者、工具及原件。旧记录仍可按原范围查阅。
- Why: #117 v1.3，#170 双轴复核。
- Impact: 保留原判，并按同一来源复核交付。
- Validation: adapter-green.log
- Detail record: [CR-20261224-736](../entries/2026/2026-12/CR-20261224-736-review-repair.md)

### CR-20261229-345 - 辅助图缺失时保留同版用例的独立读值

- Section changed: scripts-and-validation
- Before: 有据缺图使整个阶段无法回查。
- After: 明示缺图并核验独立读值，必要截图和原件失效仍阻止取信。
- Why: UI-TEST #199 Q6，v1.4 N14、N15。
- Impact: 同版用例索引及历史。
- Validation: final.log、affected.log
- Detail record: [CR-20261229-345](../entries/2026/2026-12/CR-20261229-345-adapter-evidence.md)

### CR-20261229-346 - 写稿前按原件区分普通引用、差异和受限项

- Section changed: scripts-and-validation
- Before: 按整步状态过滤后可能将错项当成缺项，按结果行计算动作。
- After: 复核冻结等级、版本、动作、原图与结果，保留受限事实并按原动作计数。
- Why: UI-TEST #200，T60。
- Impact: P1 写稿前查询与回流。
- Validation: green3.log、green4.log、affected.log
- Detail record: [CR-20261229-346](../entries/2026/2026-12/CR-20261229-346-predraft.md)


### CR-20261229-348 - 核实补探回执归属并保留跨尝试占用

- Section changed: scripts-and-validation
- Before: 错路线、错等级、错分支的新回执可能被接受。更换尝试或重交同一失败运行可能重新认领。
- After: 新回执核对原分支和获准执行者，按业务对象保留防重记录。首次返回即占用运行号。
- Why: UI-TEST #200，T60 复审。
- Impact: 写稿前补探和回执重开。
- Validation: green1.log、green2.log、green3.log、frozenlevel.log、green4.log
- Detail record: [CR-20261229-348](../entries/2026/2026-12/CR-20261229-348-probe-receipts.md)

### CR-20261229-349 - 补探回执跨审批批次只认领一次

- Section changed: scripts-and-validation
- Before: 失败回执的运行号只在同批内防重，换审批后可能重复计次或满足另一项。
- After: 在项目账本原子认领，重开保留跨批拒认，独立新运行和正常历史仍可用。
- Why: UI-TEST #200，T60 AC4。
- Impact: 写稿前补探和回执重开。
- Validation: red.log、green.log、compat.log
- Detail record: [CR-20261229-349](../entries/2026/2026-12/CR-20261229-349-probe-claims.md)
