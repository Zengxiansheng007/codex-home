# CR-20261229-345 - 辅助图缺失时保留同版用例的独立读值

| Field | Value |
|---|---|
| Status | applied |
| Target Skill | ui-test |
| Change Type | changed |
| Scope | scripts-and-validation, downstream-and-handoff |
| Source | UI-TEST #199 Q6，#117 v1.4 N14、N15，同版用例交付 |
| Baseline | 5eeea5998f0a49ca35aafd7cb2357fad643a71f9 |
| Author | Codex |

## Summary

辅助图缺失时保留同版用例的独立读值。索引和历史都保留缺图原因与原观察指针，不把未取得的图列为有效截图。

## Context And Problem

合成阶段的同一操作有两项独立读值。封存器以 see-original 指向原始缺图原因，查询按路径打开占位符触发 KeyError，整个阶段丢失。只跳过打开仍会因一项缺图把两个读值都改为待定。

## Sections Changed

| File | Section | Change Summary |
|---|---|---|
| scripts/ui_test_core/evidence_query.py | 阶段、截图和读值核验 | 逐个核对缺图声明与同一步原件，区分辅助图和必要证据 |
| tests/test_stage_delivery.py | 同版用例回查 | 纯缺图、混合图、原件失效和矛盾标记的离线对照 |
| tests/test_comparison_types.py | 原生事实归属 | 补齐 #170 新增的阶段和核验者，六类类型错配分别覆盖有图与缺图 |

## Decision And Alternatives

按 evidence 的 picture_rows 生成顺序核对同一位置的原始观察。保留缺口，避免跳过所有无路径项或放行全部 missing_screenshot。复用既有计划、原生事实、文件摘要和读值比较。

## Detailed Change

仅有能定位原始原因的缺图项时，独立文件支持的同版结果沿用原判。需要截图判定、图片错配、实际文件删除或改动、身份不符及读值依据发生变化时仍不得取信。历史重开按原件重算。

## Impact Analysis

case-delivery、case-index、case-history 共用只读查询。P1 对原图的完整性检查保留。未修改发布器、执行策略或正式结果。

## Validation Evidence

| Check | Command or Method | Result | Evidence |
|---|---|---|---|
| 基线复现 | 原件查询及 pytest -k declared_missing | B04 两项，B05 零项，新增两例均失败 | before.log、red.log |
| 原件对照 | 离线重开新旧索引 | B04 全文一致，B05 恢复两项且保留缺图，129 份文件摘要不变 | final.log |
| 夹具核查 | 直接加载基线查询模块复核原用例 | 基线与首轮同样六例正控缺阶段和核验者，补齐后保留全部原断言 | oldcompare.log、green.log |
| 定向回归 | pytest 同版交付、查询、P1 和原生断言相关测试 | 55 项、25 个子测试通过 | affected.log |

## Safety And Privacy

仅使用本地合成原件与临时夹具。检查增量未包含真实业务值、凭据或私有路径。无网页动作、模型调用、安装或发布。

## Risks And Follow-up

仅覆盖指定版本离线适配层。缺图项仍需作为证据质量缺口单列，不能以离线检查代替现场验收。

Refs: UI-TEST #117, #199
