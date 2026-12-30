# CR-20261222-904 - 统一原生比较与适配层历史查询的嵌套值类型

| Field | Value |
|---|---|
| Status | applied |
| Target Skill | ui-test |
| Change Type | changed |
| Scope | scripts-and-validation, downstream-and-handoff |
| Source | UI-TEST #117 v1.3 与 #172 的兼容决策 |
| Baseline | d5bbecd |
| Author | Codex |

## Summary

统一原生比较与适配层历史查询的嵌套值类型

## Context And Problem

合并两套调用约定后，保留同版用例和逐项读值的同时仍需支持普通 Packet、原执行器及已有运行记录。

## Sections Changed

| File | Section | Change Summary |
|---|---|---|
| scripts/ui_test_core/result_checks.py, tests/test_comparison_types.py | 探索交付 | 统一原生比较与适配层历史查询的嵌套值类型 |

## Decision And Alternatives

沿用原有阶段交付和证据索引，不另起执行器或报告。

## Detailed Change

布尔与数值在数组和对象内不可互作证明。跨类型证据保留引用并标为不可读，不允许将错误的通过写回。

## Impact Analysis

未绑定步骤保留原路径。正式测试仍使用 V5。

## Validation Evidence

| Check | Command or Method | Result | Evidence |
|---|---|---|---|
| 兼容性 | 两路 8 个布尔反例由失败转为通过，2704 组原生、宿主与适配层对照结果一致 | 见本地候选检查记录 | 合成样本及原回执副本，未作为真实业务验收 |

## Safety And Privacy

仅使用受控程序路径。无新增模型、页面、安装或发布权限。敏感字段扫描随候选验证。

## Risks And Follow-up

原生路线和真实环境需分别验收。历史观察不得追认为新执行。

Refs: #117, #172, coedx-home#298
