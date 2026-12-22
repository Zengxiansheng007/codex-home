# 同版步骤绑定与发布后回查

调用方选择受信任的 UI_TEST_SUITE 和 UI_TEST_CASE_ADAPTER 绝对目录，仅对本次进程生效。不要从用户提供的 JSON 里取程序路径。先用本包的 ui_test_suite.py --suite <宿主> case-plan <请求> 核对材料和选区，输出保存为项目内的 planFile。动作前保留 Session 和宿主的核准检查。不要把评审稿当执行输入。

宿主在运行前调用 `python -B -X utf8 scripts/ui_test_suite.py case-validate <项目绝对目录>`。从标准输入传入 UTF-8 JSON，包含 stage（midscene 或 explore-chrome）、run_id 和 cases。每例提供 case_id、宿主 branch_id、业务 source_branch_id、attempt_ref 和按原顺序排列的完整 planned_steps。每步含 step_id、result_checks、case_binding 和 case_plan_sha256。业务分支取自已批准的 original_case.source_branch_id，与 case_binding.branch_id 及原稿和判据中已声明的业务分支逐项核对。宿主独立核准计划指纹及本次实参，不能从待核回执反推批准值。

预检仅回读原件与计划，成功返回 `{"validated": true}`，失败退出码为 2。无需运行目录，不生成报告或索引，不代表动作已获准。旧历史查询仍按原有约定处理。

## 原生绑定

使用支持 v1.3 的宿主时，按原始预期分别准备本次动作和断言。两路均可从同一接口取得元数据。

```js
const {metadata} = bindCaseStep({
  project, planFile, caseId, stepId, branchId, runId, attemptId, values,
  strategy, objectId, native: true
});
```

branchId 指原稿业务分支，宿主另存执行分支。将 metadata 展开到相应的执行步骤，保留原始业务目标、用例要求和逐项预期。原生模式只准备绑定，不接受 fields 或 observeStep，也不返回 readback。保留宿主 case-validate 和动作授权。Midscene 在当前页面完成操作和原生断言。Chrome 由官方 MCP 操作，Codex 根据操作后的新快照或原图判定。逐项原件随标准阶段发布。绑定成功不能证明动作或业务成功。用户或用例要求的技术检查不得省略。

## 按需字段回读

使用原有脚本路径时省略 native，按步骤调用 scripts/case_readback.cjs。每个检查项按 id 提供唯一定位。selector 和 areaSelector 指实际控件和可见区域。read 可选 value、text、checked、number。公用控件名称可显式声明 controlLabel，并用同一行唯一可见字段名确定对象。重复行、错名和多个候选均不能通过。无语义标签的只读文字可用唯一的类或 ID 选择器作为判据 target。

```js
const {metadata, readback} = bindCaseStep({
  project, planFile, caseId, stepId, branchId, runId, attemptId, values, strategy, fields, observeStep
});
// Chrome
const plannedStep = {...approvedChromeStep, ...metadata};
const bound = await bindChromePage(browser, selectedPage, readback);
// Midscene
const step = {...approvedStep, ...metadata}; // 同时放入 plannedSteps
const check = await readback(page, verify, authorizedAction);
record({...step, ...check, operation, action_actor:'midscene', action_count:dispatchCount});
```

runId、attemptId 取本次宿主运行号和尝试号。values 复用本任务 Session 的同一份运行值，缺变量时在动作前停止。只允许非敏感业务判据，绑定中仅保留判据引用的变量。唯一只读文本选择器记为 selector 归属，不能当作实际标签。

绑定会在动作前核对原件、选区、指纹和执行器。使用字段回读时在项目下生成独立的 case-facts 文件，保留事实、归属、具体值及字段定位，按原计划调用 case-verify。只记录已授权非敏感读值。用例、步骤、尝试和分支来自正式计划和宿主运行。若需要稳定对象标识，在绑定传入 objectId，并在实际回执中独立提供 object_id。不能用期望值替代现场身份。

标准发布器在 stage.json 完成后执行 case-delivery。其输入是本次阶段的 observations.json，按计划枚举独立结果，含未执行项。输出的 case_index 和 case_history 给出机器文件路径。用 case-history 查询时将索引内容作为 sources 元素，scope 可按 branch_id 和 result_id 等缩小范围。检查 gaps 和每项 result_status。case_version 为业务版本，version 为既有执行版本，context_ref 指向本轮原始用例计划。旧记录缺省不补造。仅重建索引时在项目内调用 case-delivery，不重新执行。

同一步缺少必要读值时，仍逐项核对计划中的结果。保留已证实的不符和独立读到的值。未读到的项按实际状态保留 unreadable、not-ready 或 not-run，不填 actual。步骤状态本身不能证明所有断言通过。没有已证实的不符且缺必要读值时，业务结论为未判定。已绑定计划的 passed 和 mismatch 须能查回原件中的同项实值并符合原比较规则。证据或判据错配时查看 pending 与 gaps，不用步骤描述代填。
