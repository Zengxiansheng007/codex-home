# CR-20261222-117 - 必要读值缺项时保留已核实的结果

| Field | Value |
|---|---|
| Status | applied |
| Target Skill | ui-test |
| Change Type | fixed |
| Scope | scripts-and-validation / references-and-assets / downstream-and-handoff |
| Source | UI-TEST #117 v1.3 Q4，EA-08 接口兼容 |
| Baseline | 5d2aad2f2b53865603ff5d5ea1d2566c96a7b20b |
| Author | Codex |
| Related Records | CR-20261222-251 |

## Summary

回读缺项不覆盖原失败。查询同版计划的逐项读值时，区分观察概述、已核对的实值和未读项。

## Context And Problem

原回读只在控件实际值存在时保留失败。原查询可以接受未读项声称的实值、缺少文件引用的通过状态，以及与比较规则相反的判定。

## Sections Changed

| File | Section | Change Summary |
|---|---|---|
| scripts/field_readback.cjs | withFieldReadback | 保留失败并追加缺项说明 |
| scripts/ui_test_core/evidence_query.py | _stage、_reading、_result、_bind | 只使用能核对的计划判据，不将步骤描述作为绑定项实值 |
| references/case-delivery.md | 结果回查 | 标明缺项处置 |
| tests/test_case_readback.cjs、tests/test_stage_delivery.py | 公开调用入口 | 缺项、错配、证据指针与原件漂移 |

## Decision And Alternatives

继续使用封存的逐项结果和既有比较器，不从步骤状态推断独立结果。无绑定计划的旧证据保持原查询约定。

## Detailed Change

对已绑定的 passed 和 mismatch 复核预计值、类型、比较规则、证据文件、摘要和指针。缺项保留其原因。无法核实时保留 pending 和缺口，不重放页面动作。

## Impact Analysis

兼容宿主交付的 unreadable 与 not-run。宿主负责业务汇总及 HTML。适配层返回索引和历史，不改 P1 决策。

## Validation Evidence

| Check | Command or Method | Result | Evidence |
|---|---|---|---|
| 缺项覆盖原失败 | node --test tests/test_case_readback.cjs | 先复现 blocked 覆盖 failed，修正后 5 项通过 | adapter-q4-red-field.log、adapter-q4-node.log |
| 三项中缺一项 | case-delivery 生成后读回索引和历史 | 原有缺项可交付，首次反例错误保留 0，修正后通过 | adapter-q4-red-history.log、adapter-q4-python.log |
| 计划被改动 | 生成索引后移除判据编号 | 首轮复现 KeyError，修正后 31 项与 11 个子测试通过 | adapter-q4-red-changed.log、adapter-q4-final.log |
| Skill 校验 | validate_create_skill.py，另加 --require-change-records | 结构和记录均无发现 | adapter-q4-structure.log、adapter-q4-records.log |
| 敏感内容 | 10 个变更文件扫描 | 无命中 | adapter-q4-scan.log |

## Safety And Privacy

使用隔离合成数据。记录仅含用例构造和本地日志名。未外发、安装或访问真实业务。

## Risks And Follow-up

本轮验证局限于适配层和离线字段回读。真实路线和宿主报告合验由 UI-TEST 另行记录。
