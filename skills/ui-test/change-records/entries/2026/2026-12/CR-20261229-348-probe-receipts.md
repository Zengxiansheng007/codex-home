# CR-20261229-348 - 核实补探回执归属并保留跨尝试占用

| Field | Value |
|---|---|
| Status | applied |
| Target Skill | ui-test |
| Change Type | fixed |
| Scope | scripts-and-validation, downstream-and-handoff |
| Source | UI-TEST #117 一期 T60 #200 复审 |
| Baseline | 7021940cca6caa125f769294899e410957393436 |
| Author | Codex |

## Summary

补探回执和重开共用归属检查。每个运行只认领一次，原任务的未知派发不随新尝试重置。

## Context And Problem

原校验只比较请求显式提供的分支，未核对新回执等级和执行者。失败后未占用返回运行号。账本以来源运行号和尝试号标识任务，重新批准后可能再次派发。

## Sections Changed

| File | Section | Change Summary |
|---|---|---|
| scripts/ui_test_core/p1_probe.py | 领取和回执 | 验证原分支、P0 和执行者。保留真实次数，拒绝重复运行。 |
| scripts/ui_test_core/task_journal.py | begin | 领取事务内可选核对冲突占用，原调用不变。 |
| references/p1-return.md | 原件和任务归属 | 说明变更来源和重开的处理。 |
| tests/test_evidence_query.py | 原件样本 | 支持真实区分路线、尝试和分支的离线样本。 |
| tests/test_p1_probe.py | 回执 | 交叉路线复用、实际次数、同一运行及独立运行。 |
| tests/test_predraft_evidence.py | 防重 | 原计划等级、分支、旧账、换号和独立对象。 |
| ../../tests/test_p1_return.py | 交接 | 核对写稿入口与重开后的可选范围。 |

## Decision And Alternatives

批准仍绑定完整请求与指定原件。复用 TaskJournal 及其独占事务，核对同一效果的旧占用，不迁移或改写历史记录。仅按明确指定、直接原件一致且不依赖索引补充的对象 ID 区分独立对象。

## Detailed Change

已有 P0 可跨路线复用。新阶段由原分支和获准路线约束。首次返回即占用运行号，重复返回次数未知。换执行者、版本或尝试不改变同一效果的占用。

## Impact Analysis

写稿侧仍能接续独立项。只读重开无新派发。旧版按运行和尝试登记的记录无法区分对象，按同一用例分支步骤保守防重。

## Validation Evidence

| Check | Command or Method | Result | Evidence |
|---|---|---|---|
| 回执与写稿交接 | pytest 两条路线及交接 | 修复前 9 失败，修复后 38 通过 | red1.log、green1.log |
| 同批运行号 | pytest 重复和独立运行 | 修复前 1 失败，修复后 2 通过 | red2.log、green2.log |
| 未决占用 | pytest 换号、旧记录与独立对象 | 修复前 4 失败，修复后 8 通过 | red3.log、red3b.log、green3.log |
| 冻结计划 | pytest 原生等级与编写分支 | 3 通过 | frozenlevel.log |
| 旧索引对象标签 | pytest 标签替换及防重 | 修复前 1 失败，修复后 9 通过 | red4.log、green4.log |

## Safety And Privacy

本地合成原件和审批样本。无浏览器、业务访问、外发或模型调用。

## Risks And Follow-up

宿主仍负责实际权限和动作安全。复杂历史的自动推导不在本次修复范围。

Refs: UI-TEST #117, #200
