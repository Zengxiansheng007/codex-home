# CR-20261224-736 - 绑定历史所属阶段与原生断言者

| Field | Value |
|---|---|
| Status | applied |
| Target Skill | ui-test |
| Change Type | fixed |
| Scope | scripts-and-validation, downstream-and-handoff |
| Source | #117 v1.3 · #170 双轴审查 |
| Baseline | 7d7db38b40847e7e07a5090f459ab255de0a7480 |
| Author | Codex |
| Related Records | #170 |

## Summary

绑定历史所属阶段与原生断言者。

## Context And Problem

自洽的错路断言可能沿用通过。

## Sections Changed

| File | Section | Change Summary |
|---|---|---|
| skills/ui-test/scripts/ui_test_core/evidence_query.py | #170 | 绑定历史所属阶段与原生断言者 |
| skills/ui-test/tests/test_native_mapping.py | #170 | 绑定历史所属阶段与原生断言者 |

## Decision And Alternatives

继续从已核实的原件按项判定。任一项缺证时保留缺口，不能用整步状态代替逐项来源。

## Detailed Change

用已登记阶段、原始观察路线和本步断言者核验逐项执行者、工具及原件。旧记录仍可按原范围查阅。

## Impact Analysis

已封存的原始观察和审批范围不变。历史查询及下游判断按各自原始来源复核。

## Validation Evidence

本地受控任务为“核对本次报告结论和可复用的原件”。证据相对 checks/170/review-f052977/repair。

| Check | Command or Method | Result | Evidence |
|---|---|---|---|
| 受控正反检查 | pytest 或 node --test，参数在日志首行 | 通过 | adapter-green.log |
| Skill 包和索引 | validate_create_skill.py 常规及 --require-change-records | 见候选日志 | package-736-base.log、package-736-strict.log |

## Safety And Privacy

仅隔离合成输入。新增内容敏感项检查见 scan.json。不调用真实业务、模型或外部服务。

## Risks And Follow-up

仅验证本地候选行为。对应现场资格、完整套件和正式 PR 另行核对。

Refs: #117、#170
