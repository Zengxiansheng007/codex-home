# P1 写前的定向补探

使用选定的 UI-Test `scripts` 中 `ui_test_core.p1_probe.collect_facts(request)`。已有完整稿时继续选定执行器的整稿比对和 `p1_handoff`，该函数拒绝完整稿。正常写前从用例侧 `request_review` 进入。只查询传 request，不注入执行器。

- request 固定 project、module、environment、已评测试点 version、strategy（explore 或 explore-chrome）。sources 是 `index_stage` 交回的同模块 P0 已发布索引，按[历史查询](evidence-query.md)复核所有文件摘要、原图、尝试和实际观察。按真实等级和原始归属登记，不以人工答复替代报告。
- items 每项含拟写 case_id、已评 branch_id、按序选择的独立结果序号 result_ids（从 1 起），以及所有直接事实 id 的 requires。facts 每项指定 id、直接 P0 的 case_id 与 version、step_id、kind（entry、option、data、operation、read、wait）、需核对的完整读值 criterion。用 run_id、attempt_id、source_branch_id 消除历史歧义。可用 action、object_ref、page 进一步核对动作、对象和页面归属。能读到而与既定判据相反的事实进入 differences，交回业务裁决。共享一个事实编号即共享同一事实，不共享上游预期。
- 对缺少的新事实用 arrival 依序列出必要到达步骤。先读 stops、items、probe_plan。无直接 P0 报告时等待相应用例。全部命中时无动作。Midscene 另需明确 model_scope 及模型外发批准。无权限、缺回读、缺图或读值不符时保留停点，不能用补探开关绕过。
- 仅由宿主核定现行执行许可和选择执行器后注入 executor(job)，每次只交获准的到达步骤和一个缺证事实。宿主负责核验人工原答与权限、执行现有步骤许可和防重、同页核实、标准阶段发布。approval 是获准本地 JSON 的 path 和 sha256，原件需含 action=probe、scope 等于完整 probe_plan、有据可查的 reply。审批范围变化须重新核对。
- executor 只交回本次新阶段的 `index_stage` 结果。新回执仍须为 P0，每个执行步骤的 stage_type 与 observation_stage 都须对应获准路线（explore 对应 midscene，explore-chrome 对应 explore-chrome），运行分支和编写分支均须匹配 direct_source。原有 P0 仍允许跨路线查询。新阶段可以有自己的尝试号，阶段内逐步核对同一尝试、身份、顺序、原图和读值，禁止由当前步骤倒推出前一步已经执行。actions_taken 表示这次获准补探可核对的实际动作数。回执缺失、次数无法确认或派发后仅返回矛盾的零次时为 null，禁止重试。保留 stops，不自动发起业务操作。captures 可用于随后只读重验。

## 写稿前的引用范围

原计划中的用例等级优先。旧格式缺少原生等级时仍可给出本轮已核准的登记上下文。新旧索引都会重读原件。fact.version 可用原阶段 version 或同版用例 case_version，另给 case_version、execution_version 和 case_plan_sha256 可同时限定两种版本与原计划摘要。branch_id 是编写侧分支，source_branch_id 是运行分支。object_id、object_ref、page、action 与 result_id 按原值核对。若未显式指定，仍须从原件取得唯一普通事实及对象与页面。原步骤有多个结果时，指定其中一项也不启动自动推导。

逐项查看 prior、differences 与 restricted。restricted 的 observed 保留相关原件、实值和原判，reason 说明限制。整步失败、仅缺辅助图、多结果、错对象、错版、错项和证据异常均不生成派发计划。已证不符保留差异，不以补探覆盖。需要原时点整页图时另看 essential_image_missing。受限项只暂停依赖它的拟写项。

普通缺项计划会绑定 direct_source 和完整请求摘要。批准必须对应本次原件、拟写选区、路线、模型范围及必要步骤。计划变更后重新取得原答。写稿前不派发新的 operation。仅实际获准并注入执行器时，复用 TaskJournal 在原阶段所属项目根的 p1-probe.sqlite3 记录独占派发、已知结果或未知。同一项目、环境、模块、P0 用例、运行分支和目标步骤按原件可核的对象 ID 防重。只有明确指定目标 ID、直接来源能证明唯一对象且不依赖索引补充的同值标签时，才区分不同对象。缺少可靠 ID 或仅有按运行和尝试登记的旧占用时，保守阻止同一目标步骤再次派发。运行号、尝试、批准和执行者仍随本次领取留痕。改任务名、换号、换版本、换执行者、换批准文件路径或改事实编号均不重置占用。记录不可用则不派发。实际动作的许可、必要抵达步骤的安全与跨业务任务防重继续由宿主核对。纯查与重开只读，不能通过复核回执调用执行器。

同一项目的补探按运行号跨批次核对。第一次交回可识别的新运行时，项目账本将运行号绑定到原审批摘要、事实编号和返回索引摘要。即使步骤、路线、分支、等级或读值不符，也保留可核实的次数和原判。换审批或换补探项后再次交回同一运行，重复项不获确认，批次实际次数为 null。其他独立项交回真正的新运行仍可核实。原运行仍可按历史来源只读查询。

只读重开会重新核对原件。项目账本存在时，只读核对首次认领，兼容旧账中已记录的返回运行号。跨批重复的 captures 项自动封存原索引和首次认领信息，离线副本没有账本时也保留拒认。原有正常回执结构不变。重开不创建账本、不再派发。
