# CR-20261229-349 - 补探回执跨审批批次只认领一次

| Field | Value |
|---|---|
| Status | applied |
| Target Skill | ui-test |
| Change Type | fixed |
| Scope | scripts-and-validation, downstream-and-handoff |
| Source | UI-TEST #117 一期 T60 #200 复审 |
| Baseline | 6ddbc251cd6cc6f4eecbb691f637947b2a5147f7 |
| Author | Codex |

## Summary

补探首次交回的可识别运行在项目内只认领一次。错误回执保留原始观察，换审批不能再次计次。

## Context And Problem

审批 X 收到运行 R 的 Y，随后审批 Y 仍收到 R。调用内的运行号集合随批次重置，第二批及其只读重开都会误确认 Y。

## Sections Changed

| File | Section | Change Summary |
|---|---|---|
| scripts/ui_test_core/p1_probe.py | 回执 | 接收和只读重开均核对首次归属。重复原件连同原认领信息封存。 |
| scripts/ui_test_core/task_journal.py | 运行归属 | 原账本内事务认领和只读核对，兼容旧操作事件。 |
| references/p1-return.md | 写前补探 | 补充跨审批认领、旧账和离线重开说明。 |
| tests/test_p1_probe.py | 跨批回执 | 新旧运行、只读复核、缺账副本、旧账及历史。 |
| tests/test_predraft_evidence.py | 冻结计划 | 核对原生等级和同一回执跨审批的拒认。 |

## Decision And Alternatives

沿用原项目的 TaskJournal，在同一事务内查询和登记首次归属。无需人工填写标志，不新增数据库或改写历史。

## Detailed Change

首次运行绑定审批摘要、事实编号和索引摘要。已知运行重复返回时，保留实值，次数未知，相关项暂停。旧账沿用原操作中已保留的运行号和审批摘要。

## Impact Analysis

只读重开不领取派发。缺账的离线副本保留封存时的拒认。原有正常回执、历史引用和独立新运行可用。

## Validation Evidence

| Check | Command or Method | Result | Evidence |
|---|---|---|---|
| 同批、跨批直收与只读重开 | pytest 旧候选 | 2 失败，4 通过 | red.log |
| 补探、历史和写稿交接 | pytest 定向回归 | 54 通过 | green.log |
| 原生冻结计划、旧账、无账副本 | pytest 扩展定向回归 | 22 通过 | compat.log |

## Safety And Privacy

仅用本地合成回执与审批样本，未执行浏览器动作、模型调用或真实写入。

## Risks And Follow-up

无账旧副本只能复核封存内容，不能追溯没有记录的其他批次。宿主仍负责业务许可和未决动作处置。

Refs: UI-TEST #117, #200
