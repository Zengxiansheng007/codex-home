# CR-20261222-119 - 核对原生断言的执行和用例分支

| Field | Value |
|---|---|
| Status | applied |
| Target Skill | ui-test |
| Change Type | changed |
| Scope | scripts-and-validation, safety-and-governance, downstream-and-handoff |
| Source | UI-TEST #117 v1.3 与 #172 的兼容决策 |
| Baseline | c88d9b2 |
| Author | Codex |

## Summary

核对原生断言的执行和用例分支

## Context And Problem

合并两套调用约定后，保留同版用例和逐项读值的同时仍需支持普通 Packet、原执行器及已有运行记录。

## Sections Changed

| File | Section | Change Summary |
|---|---|---|
| scripts/ui_test_core/evidence_query.py、tests/test_native_mapping.py | 探索交付 | 核对原生断言的执行和用例分支 |

## Decision And Alternatives

沿用原有阶段交付和证据索引，不另起执行器或报告。

## Detailed Change

区分宿主执行分支和功能用例分支。按原件复核原生工具、结果归属、业务对象、断言者和执行引用，同值不允许跨分支或对象借用。沿用旧回执格式。

## Impact Analysis

未绑定步骤保留原路径。正式测试仍使用 V5。

## Validation Evidence

| Check | Command or Method | Result | Evidence |
|---|---|---|---|
| 兼容性 | test_native_mapping.py 先复现两路线共 12 项误收，修复后含两个正例在内 14 项全部符合；test_evidence_query.py 16 项通过。 | 见本地候选检查记录 | 合成样本及原回执副本，未作为真实业务验收 |

## Safety And Privacy

仅使用受控程序路径。无新增模型、页面、安装或发布权限。敏感字段扫描随候选验证。

## Risks And Follow-up

原生路线和真实环境需分别验收。历史观察不得追认为新执行。

Refs: #117, #172, coedx-home#298
