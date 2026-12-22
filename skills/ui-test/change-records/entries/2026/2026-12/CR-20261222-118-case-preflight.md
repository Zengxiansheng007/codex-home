# CR-20261222-118 - 在运行目录创建前核对逐项绑定

| Field | Value |
|---|---|
| Status | applied |
| Target Skill | ui-test |
| Change Type | added |
| Scope | scripts-and-validation / references-and-assets / downstream-and-handoff |
| Source | UI-TEST #117 v1.3 Q1、Q4 适配接口 |
| Baseline | ae116c447e5e38fa9b2f37fe0d53689c0e1206e9 |
| Author | Codex |
| Related Records | CR-20261222-117 |

## Summary

宿主可在创建运行目录前核对计划、原件和批准的业务分支。查询旧原件时仍执行原回流逻辑。

## Context And Problem

既有 project_bindings 要求先有 observations.json。交付后发现原件变动或分支错配，已错过操作前的核对时机。

## Sections Changed

| File | Section | Change Summary |
|---|---|---|
| scripts/ui_test_suite.py | case-validate | 从标准输入接收宿主投影 |
| scripts/ui_test_core/case_delivery.py | validate_projection、_bindings | 复用计划、变量与逐项比对，预检项目原件及分支 |
| tests/test_case_validate.py | 两路离线入口 | 校验无副作用、错配、多个尝试、顺序及动态类型 |
| references/case-delivery.md | 调用说明 | 说明批准来源和责任边界 |

## Decision And Alternatives

原校验与预检共用计划解析和逐项绑定。无需为预检创建临时阶段或修改已交付原件。宿主分支和业务分支可不同。

## Detailed Change

按批准选区和计划顺序核对每个尝试的全部原步骤。独立比较原件摘要、Agent 分支声明、冻结计划、收到的逐项判据和实参。拒绝未知变量、漏项及重复尝试。

## Impact Analysis

只读入口返回 validated，不发放许可。宿主负责从已批准材料传入选区、业务分支、计划指纹与实参。不把预检成功计为实跑。

## Validation Evidence

| Check | Command or Method | Result | Evidence |
|---|---|---|---|
| 失败复现 | pytest tests/test_case_validate.py | 原入口不识别预检，初版遗漏原稿和选区核对 | adapter-preflight-red.log、adapter-preflight-red-checks.log |
| 适配层回归 | pytest tests/test_case_validate.py tests/test_stage_delivery.py tests/test_case_intake.py tests/test_evidence_query.py | 77 项和 11 个子测试通过 | adapter-preflight-green.log |
| 旧版计划 | 两路 Todo 合成样本，补充已知业务分支，核对同版原件 | 两路预检均返回 validated | adapter-preflight-todo.log |

## Safety And Privacy

仅使用隔离数据与已存合成样本。检查项目文件无新增或改写。结构检查和敏感内容扫描见 adapter-preflight-records.log、adapter-preflight-scan.log。

## Risks And Follow-up

本轮只核对预检接口，宿主调度与真实执行分开验收。工具无法独立鉴别宿主提供的授权或原材料批准人。
