# CR-20261222-914 - 逐项判据及历史原件按嵌套类型核对

| Field | Value |
|---|---|
| Status | applied |
| Target Skill | ui-test |
| Change Type | changed |
| Scope | scripts-and-validation, downstream-and-handoff |
| Source | UI-TEST #117 v1.3 与 #172 的兼容决策 |
| Baseline | b951afd |
| Author | Codex |

## Summary

逐项判据及历史原件按嵌套类型核对

## Context And Problem

合并两套调用约定后，保留同版用例和逐项读值的同时仍需支持普通 Packet、原执行器及已有运行记录。

## Sections Changed

| File | Section | Change Summary |
|---|---|---|
| scripts/ui_test_core/case_intake.py, result_checks.py, evidence_query.py, tests/test_comparison_types.py | 探索交付 | 逐项判据及历史原件按嵌套类型核对 |

## Decision And Alternatives

沿用原有阶段交付和证据索引，不另起执行器或报告。

## Detailed Change

选区声明、控件归属、回执、索引与原始读值按层核对类型。历史回查遇布尔值与数值替换时保留缺口，原封存不改写。

## Impact Analysis

未绑定步骤保留原路径。正式测试仍使用 V5。

## Validation Evidence

| Check | Command or Method | Result | Evidence |
|---|---|---|---|
| 兼容性 | pytest test_comparison_types.py test_evidence_query.py test_case_intake.py test_case_validate.py test_case_session.py | 修复前 7 失败，修复后 87 通过及 11 子测试通过 | 合成样本，未作为真实业务验收 |

## Safety And Privacy

仅使用受控程序路径。无新增模型、页面、安装或发布权限。已检查增量，未发现敏感字段或私有地址。

## Risks And Follow-up

原生路线和真实环境需分别验收。历史观察不得追认为新执行。

Refs: #158, #117, #172, coedx-home#298
