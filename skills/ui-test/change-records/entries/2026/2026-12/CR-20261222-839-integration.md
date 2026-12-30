# CR-20261222-839 - 允许双路线按同版计划直接绑定原生断言

| Field | Value |
|---|---|
| Status | applied |
| Target Skill | ui-test |
| Change Type | changed |
| Scope | core-skill-md, scripts-and-validation, references-and-assets, downstream-and-handoff |
| Source | UI-TEST #117 v1.3 与 #172 的兼容决策 |
| Baseline | 8aef898 |
| Author | Codex |

## Summary

允许双路线按同版计划直接绑定原生断言

## Context And Problem

合并两套调用约定后，保留同版用例和逐项读值的同时仍需支持普通 Packet、原执行器及已有运行记录。

## Sections Changed

| File | Section | Change Summary |
|---|---|---|
| SKILL.md, scripts/case_readback.cjs, tests/test_case_readback.cjs, references/case-delivery.md, references/field-readback.md | 探索交付 | 允许双路线按同版计划直接绑定原生断言 |

## Decision And Alternatives

沿用原有阶段交付和证据索引，不另起执行器或报告。

## Detailed Change

复用计划、版本、选区和动态值校验。显式 native 仅返回逐项元数据，不需字段定位。省略该选项时保留原有检查。实际读值由宿主原生断言提供。

## Impact Analysis

未绑定步骤保留原路径。正式测试仍使用 V5。

## Validation Evidence

| Check | Command or Method | Result | Evidence |
|---|---|---|---|
| 兼容性 | Node 七项含旧版隔离浏览器两项通过。以两条真实读值回核相同计划元数据，未追加操作。 | 见本地候选检查记录 | 合成样本及原回执副本，未作为真实业务验收 |

## Safety And Privacy

仅使用受控程序路径。无新增模型、页面、安装或发布权限。敏感字段扫描随候选验证。

## Risks And Follow-up

原生路线和真实环境需分别验收。历史观察不得追认为新执行。

Refs: #117, #172, coedx-home#298
