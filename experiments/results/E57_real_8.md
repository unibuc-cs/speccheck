# Evaluation of the change check (1 runs per spec, 8 answers per question, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-15T06:18:01)

90 specs, 90 runs scored.

Asked of the LLM, on average per run: 172 requests, 184,824 tokens of prompts and 129,967 tokens of answers. The round took 100 minutes, many runs at once on the server.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | planted | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|
| default | 17/21 | 17/21 | 0/0 | 402 | 0/0 | 0/0 | 120 |
| doubtful conflicts set aside | 15/21 | 15/21 | 0/0 | 110 | 0/0 | 0/0 | 48 |
| without assumed facts and links | 11/21 | 11/21 | 0/0 | 277 | 0/0 | 0/0 | 61 |
| without the questions about conditions | 17/21 | 17/21 | 0/0 | 414 | 0/0 | 0/0 | 124 |
| without the questions about conditions, doubtful set aside | 15/21 | 15/21 | 0/0 | 137 | 0/0 | 0/0 | 55 |
| a run read as one moment, doubtful set aside | 15/21 | 15/21 | 0/0 | 110 | 0/0 | 0/0 | 48 |
| examples read as rules, doubtful set aside | 15/21 | 15/21 | 0/0 | 110 | 0/0 | 0/0 | 48 |
| links that only rename not asked about, doubtful set aside | 15/21 | 15/21 | 0/0 | 110 | 0/0 | 0/0 | 48 |
| one example of a conflict is enough, doubtful set aside | 15/21 | 15/21 | 0/0 | 110 | 0/0 | 0/0 | 48 |
| an example need not exclude the other rules, doubtful set aside | 15/21 | 15/21 | 0/0 | 110 | 0/0 | 0/0 | 48 |
| without the question whether two rules speak of the same thing, doubtful set aside | 15/21 | 15/21 | 0/0 | 110 | 0/0 | 0/0 | 48 |
| without the question whether two rules clash as they are written, doubtful set aside | 15/21 | 15/21 | 0/0 | 138 | 0/0 | 0/0 | 48 |
| without the question whether one count is a part of another, doubtful set aside | 15/21 | 15/21 | 0/0 | 110 | 0/0 | 0/0 | 48 |
| without the ends of a range, doubtful set aside | 15/21 | 15/21 | 0/0 | 110 | 0/0 | 0/0 | 48 |
| without both of step 59, doubtful set aside | 15/21 | 15/21 | 0/0 | 110 | 0/0 | 0/0 | 48 |
| without the questions whether a rule applies | 17/21 | 17/21 | 0/0 | 407 | 0/0 | 0/0 | 120 |
| without the questions whether a rule applies, doubtful set aside | 15/21 | 15/21 | 0/0 | 116 | 0/0 | 0/0 | 48 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default | 0/0 |  | 0/0 | 112 |
| doubtful findings set aside | 0/0 |  | 0/0 | 110 |
| without the questions about conditions | 0/0 |  | 0/0 | 112 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 0/0 | 110 |
| a run read as one moment, doubtful set aside | 0/0 |  | 0/0 | 110 |
| examples read as rules, doubtful set aside | 0/0 |  | 0/0 | 110 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 0/0 | 110 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 0/0 | 110 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 0/0 | 110 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 0/0 | 110 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 0/0 | 110 |
| without the question whether one count is a part of another, doubtful set aside | 0/0 |  | 0/0 | 110 |
| without the ends of a range, doubtful set aside | 0/0 |  | 0/0 | 110 |
| without both of step 59, doubtful set aside | 0/0 |  | 0/0 | 110 |
| without the questions whether a rule applies | 0/0 |  | 0/0 | 112 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 0/0 | 110 |

## Ambiguities, labels and cost (default)

- Ambiguity flags on rules of the change: 186 where nothing was planted.
- Labels: 90 of 90 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 172 requests, 184,824 tokens read, 129,967 tokens written (90 runs).

## By case (default)

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| real1__2025-08-19-add-change-commands_real | 1 | nothing expected | none | 1 | 0 | 0 |
| real1__2025-08-19-adopt-delta-based-changes_real | 1 | nothing expected | none | 1 | 0 | 3 |
| real1__2025-08-19-structured-spec-format_real | 1 | nothing expected | none | 0 | 0 | 0 |
| real1__2025-09-29-add-slash-command-support_real | 1 | nothing expected | [R19, R27]: 1, [R19, R28]: 1 | 0 | 0 | 0 |
| real1__2025-09-29-update-markdown-parser-crlf_real | 1 | nothing expected | [R1, R23]: 1 | 2 | 0 | 4 |
| real1__2025-10-14-add-kilocode-workflows_real | 1 | nothing expected | none | 0 | 0 | 0 |
| real1__2025-10-14-enhance-validation-error-messages_real | 1 | nothing expected | none | 2 | 0 | 1 |
| real1__2025-10-22-add-cline-support_real | 1 | nothing expected | none | 0 | 0 | 2 |
| real1__2025-12-23-extend-shell-completions_real | 1 | nothing expected | [R1, R5]: 1, [R2, R10]: 1, [R2, R32]: 1, [R2, R9]: 1, [R3, R10]: 1, [R3, R8]: 1, [R8, R10]: 1, [R8, R9]: 1, [R9, R10]: 1 | 0 | 0 | 4 |
| real1__2026-01-06-make-apply-instructions-schema-aware_real | 1 | nothing expected | none | 2 | 0 | 1 |
| real1__2026-07-11-add-grok-build-skills-only-support_real | 1 | nothing expected | [R1, R32]: 1, [R1, R33]: 1, [R14, R32]: 1, [R23, R32, R34]: 1, [R3, R32]: 1, [R3, R33]: 1, [R30, R32]: 1, [R30, R33]: 1, [R32, R33]: 1, [R4, R32]: 1, [R4, R33]: 1, [R5, R32]: 1, [R5, R33]: 1, [R6, R33]: 1, [R7, R32]: 1 | 1 | 0 | 8 |
| real1__2026-10-19-add-amp-support_real | 1 | nothing expected | none | 4 | 0 | 1 |
| real1__2026-10-19-add-status-next-step_real | 1 | nothing expected | [R12, R14]: 1 | 0 | 0 | 1 |
| real1__2026-10-19-fix-cli-local-date-semantics_real | 1 | nothing expected | none | 1 | 0 | 1 |
| real1__2026-10-19-fix-spec-parser-fidelity_real | 1 | nothing expected | [R1, R28, R33]: 1, [R1, R28, R37]: 1, [R1, R28, R40]: 1, [R11, R33]: 1, [R11, R37]: 1, [R11, R40]: 1, [R12, R28, R37]: 1, [R12, R28, R40]: 1, [R17, R33]: 1, [R17, R37]: 1, [R17, R40]: 1, [R2, R33]: 1, [R2, R37]: 1, [R2, R40]: 1, [R3, R28, R33]: 1, [R3, R28, R37]: 1, [R3, R28, R40]: 1, [R33, R38]: 1, [R37, R38]: 1, [R38, R40]: 1, [R4, R7, R33]: 1, [R4, R7, R37]: 1, [R4, R7, R40]: 1, [R5, R38]: 1, [R6, R38]: 1 | 3 | 0 | 16 |
| real1__2026-10-19-spec-diffs_real | 1 | nothing expected | [R12, R14]: 1, [R9, R14]: 1, [R9, R15]: 1 | 1 | 0 | 3 |
| real2__2025-08-19-add-skip-specs-archive-option_real | 1 | nothing expected | [R5, R14]: 1, [R5, R15]: 1 | 0 | 0 | 3 |
| real2__2025-08-19-adopt-verb-noun-cli-structure_real | 1 | nothing expected | none | 1 | 0 | 2 |
| real2__2025-09-29-add-agents-md-config_real | 1 | nothing expected | [R2, R18, R19]: 1 | 0 | 0 | 0 |
| real2__2025-09-29-improve-init-onboarding_real | 1 | nothing expected | [R1, R4]: 1, [R11, R13]: 1, [R4, R11]: 1, [R4, R13]: 1, [R6, R11]: 1, [R8, R11]: 1 | 0 | 0 | 0 |
| real2__2025-10-14-add-codex-slash-command-support_real | 1 | nothing expected | [R1, R4]: 1 | 1 | 0 | 0 |
| real2__2025-10-14-add-non-interactive-init-options_real | 1 | nothing expected | [R1, R17]: 1, [R1, R18]: 1, [R16, R19]: 1, [R20, R21]: 1, [R5, R19]: 1, [R6, R19]: 1 | 0 | 0 | 0 |
| real2__2025-10-14-update-cli-init-enter-selection_real | 1 | nothing expected | none | 1 | 0 | 0 |
| real2__2025-10-22-add-crush-support_real | 1 | nothing expected | none | 0 | 0 | 2 |
| real2__2025-12-28-restructure-schema-directories_real | 1 | nothing expected | [R1, R3]: 1, [R1, R4]: 1, [R1, R5]: 1 | 0 | 0 | 4 |
| real2__2026-02-17-multi-provider-skill-generation_real | 1 | nothing expected | [R12, R37]: 1, [R12, R47]: 1, [R3, R37]: 1, [R3, R47]: 1, [R9, R37]: 1, [R9, R47]: 1 | 1 | 0 | 1 |
| real2__2026-07-28-fix-schema-init-force-validation-order_real | 1 | nothing expected | [R1, R13]: 1 | 0 | 0 | 3 |
| real2__2026-10-19-add-init-agents-target_real | 1 | nothing expected | [R16, R40]: 1, [R16, R41]: 1, [R38, R50]: 1, [R47, R49]: 1 | 3 | 0 | 16 |
| real2__2026-10-19-add-validation-findings-report_real | 1 | nothing expected | [R11, R38]: 1, [R15, R19]: 1, [R40, R41]: 1 | 0 | 0 | 2 |
| real2__2026-10-19-fix-opencode-commands-directory_real | 1 | nothing expected | none | 2 | 0 | 0 |
| real2__2026-10-19-fix-windows-archive-claim-release_real | 1 | nothing expected | none | 0 | 0 | 4 |
| real2__2026-10-19-suppress-telemetry-notice-in-json_real | 1 | nothing expected | [R10, R11]: 1, [R11, R14]: 1 | 0 | 0 | 3 |
| real3__2025-08-19-add-zod-validation_real | 1 | nothing expected | none | 0 | 0 | 1 |
| real3__2025-08-19-fix-update-tool-selection_real | 1 | nothing expected | none | 0 | 0 | 0 |
| real3__2025-09-29-add-multi-agent-init_real | 1 | nothing expected | [R10, R13]: 1, [R13, R15]: 1, [R6, R15]: 1 | 2 | 0 | 0 |
| real3__2025-09-29-update-agent-file-name_real | 1 | nothing expected | [R12, R13]: 1, [R13, R16]: 1 | 1 | 0 | 3 |
| real3__2025-10-14-add-github-copilot-prompts_real | 1 | nothing expected | [R11, R32]: 1 | 6 | 0 | 2 |
| real3__2025-10-14-add-windsurf-workflows_real | 1 | nothing expected | none | 0 | 0 | 4 |
| real3__2025-10-14-update-cli-init-root-agents_real | 1 | nothing expected | [R1, R4]: 1, [R13, R24]: 1, [R13, R28]: 1 | 0 | 0 | 9 |
| real3__2025-10-22-add-factory-slash-commands_real | 1 | nothing expected | [R27, R35]: 1, [R29, R35]: 1 | 0 | 0 | 3 |
| real3__2026-01-06-add-per-change-schema-metadata_real | 1 | nothing expected | [R12, R22]: 1, [R16, R18]: 1 | 2 | 0 | 1 |
| real3__2026-04-23-add-kimi-cli-skills-only-support_real | 1 | nothing expected | none | 3 | 0 | 0 |
| real3__2026-08-15-add-dsh-support_real | 1 | nothing expected | none | 1 | 0 | 0 |
| real3__2026-10-19-add-skill-cli-auto-approval_real | 1 | nothing expected | none | 0 | 0 | 8 |
| real3__2026-10-19-fix-archive-retirement-guidance_real | 1 | nothing expected | none | 0 | 0 | 4 |
| real3__2026-10-19-fix-schemas-root-selection_real | 1 | nothing expected | [R30, R38]: 1, [R33, R37, R38]: 1 | 0 | 0 | 0 |
| real3__2026-10-19-rename-bob-to-ibm-bob_real | 1 | nothing expected | none | 1 | 0 | 0 |
| real3__2026-10-19-warn-on-purpose-placeholder_real | 1 | nothing expected | [R32, R33]: 1, [R36, R38]: 1, [R37, R38]: 1, [R4, R37]: 1, [R6, R37]: 1, [R6, R38]: 1 | 2 | 0 | 0 |
| real4__2025-08-19-bulk-validation-interactive-selection_planted | 1 | [R6, R22]: 0/1 | [R1, R2]: 1, [R7, R18]: 1 | 3 | 0 | 0 |
| real4__2025-08-19-bulk-validation-interactive-selection_real | 1 | nothing expected | [R1, R21]: 1, [R1, R2]: 1, [R4, R5]: 1, [R5, R21]: 1, [R5, R6]: 1, [R7, R18]: 1 | 3 | 0 | 0 |
| real4__2025-09-12-add-view-dashboard-command_planted | 1 | [R2, R15]: 1/1 | none | 1 | 0 | 0 |
| real4__2025-09-12-add-view-dashboard-command_real | 1 | nothing expected | [R1, R6]: 1, [R6, R8]: 1 | 0 | 0 | 0 |
| real4__2025-11-06-add-shell-completions_planted | 1 | [R5, R32]: 1/1 | [R1, R2]: 1, [R14, R22]: 1, [R14, R23]: 1, [R14, R25]: 1, [R17, R22]: 1, [R17, R23]: 1, [R17, R25]: 1 | 0 | 0 | 0 |
| real4__2025-11-06-add-shell-completions_real | 1 | nothing expected | [R1, R2]: 1, [R14, R22]: 1, [R14, R23]: 1, [R14, R25]: 1, [R17, R22]: 1, [R17, R23]: 1, [R17, R25]: 1 | 0 | 0 | 0 |
| real4__2025-12-21-add-config-command_planted | 1 | [R7, R26]: 1/1 | [R1, R10]: 1, [R1, R14]: 1, [R1, R15]: 1, [R1, R18]: 1, [R1, R20]: 1, [R1, R23]: 1, [R1, R25]: 1, [R1, R2]: 1, [R1, R3]: 1, [R1, R4]: 1, [R1, R5]: 1, [R1, R6]: 1, [R1, R8]: 1, [R10, R12]: 1, [R10, R15]: 1, [R10, R17]: 1, [R10, R18]: 1, [R10, R20]: 1, [R10, R25]: 1, [R11, R12]: 1, [R14, R17]: 1, [R14, R18]: 1, [R14, R20]: 1, [R14, R23]: 1, [R14, R25]: 1, [R15, R18]: 1, [R15, R20]: 1, [R15, R23]: 1, [R15, R25]: 1, [R18, R20]: 1, [R18, R22]: 1, [R18, R23]: 1, [R18, R25]: 1, [R2, R10]: 1, [R2, R14]: 1, [R2, R15]: 1, [R2, R18]: 1, [R2, R20]: 1, [R2, R23]: 1, [R2, R25]: 1, [R2, R3]: 1, [R2, R4]: 1, [R2, R5]: 1, [R2, R6]: 1, [R2, R8]: 1, [R20, R22]: 1, [R20, R23]: 1, [R20, R25]: 1, [R22, R25]: 1, [R23, R25]: 1, [R3, R10]: 1, [R3, R14]: 1, [R3, R15]: 1, [R3, R18]: 1, [R3, R20]: 1, [R3, R23]: 1, [R3, R25]: 1, [R3, R4]: 1, [R3, R5]: 1, [R3, R6]: 1, [R3, R8]: 1, [R4, R10]: 1, [R4, R14]: 1, [R4, R15]: 1, [R4, R18]: 1, [R4, R20]: 1, [R4, R23]: 1, [R4, R25]: 1, [R4, R5]: 1, [R4, R6]: 1, [R4, R8]: 1, [R5, R10]: 1, [R5, R14]: 1, [R5, R18]: 1, [R5, R20]: 1, [R5, R25]: 1, [R5, R8]: 1, [R6, R10]: 1, [R6, R14]: 1, [R6, R15]: 1, [R6, R18]: 1, [R6, R20]: 1, [R6, R25]: 1, [R6, R8]: 1, [R8, R10]: 1, [R8, R14]: 1, [R8, R15]: 1, [R8, R18]: 1, [R8, R20]: 1, [R8, R23]: 1, [R8, R25]: 1 | 0 | 0 | 0 |
| real4__2025-12-21-add-config-command_real | 1 | nothing expected | [R1, R14]: 1, [R1, R15]: 1, [R1, R18]: 1, [R1, R20]: 1, [R1, R25]: 1, [R1, R2]: 1, [R1, R3]: 1, [R1, R5]: 1, [R1, R6]: 1, [R1, R7]: 1, [R1, R8]: 1, [R1, R9]: 1, [R11, R12]: 1, [R14, R18]: 1, [R14, R20]: 1, [R14, R25]: 1, [R15, R18]: 1, [R15, R20]: 1, [R15, R25]: 1, [R18, R22]: 1, [R2, R14]: 1, [R2, R15]: 1, [R2, R18]: 1, [R2, R20]: 1, [R2, R25]: 1, [R2, R3]: 1, [R2, R5]: 1, [R2, R6]: 1, [R2, R7]: 1, [R2, R8]: 1, [R2, R9]: 1, [R20, R22]: 1, [R22, R25]: 1, [R3, R14]: 1, [R3, R15]: 1, [R3, R18]: 1, [R3, R20]: 1, [R3, R25]: 1, [R3, R5]: 1, [R3, R6]: 1, [R3, R7]: 1, [R3, R8]: 1, [R3, R9]: 1, [R5, R14]: 1, [R5, R15]: 1, [R5, R18]: 1, [R5, R20]: 1, [R5, R25]: 1, [R5, R9]: 1, [R6, R14]: 1, [R6, R15]: 1, [R6, R18]: 1, [R6, R20]: 1, [R6, R25]: 1, [R6, R9]: 1, [R7, R14]: 1, [R7, R15]: 1, [R7, R18]: 1, [R7, R20]: 1, [R7, R25]: 1, [R7, R9]: 1, [R8, R14]: 1, [R8, R15]: 1, [R8, R18]: 1, [R8, R20]: 1, [R8, R25]: 1, [R8, R9]: 1, [R9, R15]: 1, [R9, R18]: 1, [R9, R20]: 1, [R9, R23]: 1, [R9, R25]: 1 | 4 | 0 | 0 |
| real4__2025-12-24-add-artifact-graph-core_planted | 1 | [R3, R22]: 1/1 | [R15, R16]: 1, [R2, R22]: 1, [R9, R10]: 1, [R9, R12]: 1 | 6 | 0 | 0 |
| real4__2025-12-24-add-artifact-graph-core_real | 1 | nothing expected | [R10, R11]: 1, [R11, R13]: 1, [R9, R12]: 1, [R9, R13]: 1 | 6 | 0 | 0 |
| real4__2025-12-25-add-change-manager_planted | 1 | [R2, R15]: 1/1 | [R5, R13]: 1, [R6, R13]: 1, [R7, R13]: 1 | 2 | 0 | 0 |
| real4__2025-12-25-add-change-manager_real | 1 | nothing expected | [R5, R13]: 1, [R6, R13]: 1, [R7, R13]: 1 | 2 | 0 | 0 |
| real4__2025-12-28-add-artifact-workflow-cli_planted | 1 | [R5, R30]: 1/1 | [R25, R26]: 1, [R6, R7]: 1 | 4 | 0 | 0 |
| real4__2025-12-28-add-artifact-workflow-cli_real | 1 | nothing expected | [R2, R5]: 1, [R25, R26]: 1, [R6, R7]: 1 | 3 | 0 | 0 |
| real4__2026-01-06-opsx-archive-command_planted | 1 | [R7, R15]: 1/1 | [R10, R11]: 1 | 1 | 0 | 0 |
| real4__2026-01-06-opsx-archive-command_real | 1 | nothing expected | [R10, R11]: 1, [R12, R13]: 1 | 3 | 0 | 0 |
| real4__2026-02-17-add-feedback-command_planted | 1 | [R14, R22]: 1/1 | [R1, R7]: 1 | 1 | 0 | 0 |
| real4__2026-02-17-add-feedback-command_real | 1 | nothing expected | [R4, R13]: 1, [R4, R14]: 1, [R4, R15]: 1, [R7, R13]: 1, [R7, R14]: 1, [R7, R15]: 1 | 1 | 0 | 0 |
| real4__2026-02-17-add-opsx-onboard-skill_planted | 1 | [R3, R18]: 1/1 | none | 0 | 0 | 0 |
| real4__2026-02-17-add-opsx-onboard-skill_real | 1 | nothing expected | none | 1 | 0 | 0 |
| real4__2026-02-17-add-verify-skill_planted | 1 | [R14, R27]: 1/1 | [R11, R15]: 1, [R3, R24]: 1, [R3, R25]: 1, [R3, R26]: 1, [R4, R6]: 1 | 1 | 0 | 0 |
| real4__2026-02-17-add-verify-skill_real | 1 | nothing expected | [R3, R24]: 1, [R3, R25]: 1, [R3, R26]: 1, [R4, R6]: 1 | 1 | 0 | 0 |
| real4__2026-10-19-add-update-workflow_planted | 1 | [R2, R24]: 1/1 | [R3, R17]: 1, [R7, R18]: 1 | 4 | 0 | 0 |
| real4__2026-10-19-add-update-workflow_real | 1 | nothing expected | [R2, R22]: 1 | 3 | 0 | 0 |
| real4__2026-10-19-add-version-command_planted | 1 | [R3, R15]: 1/1 | [R10, R12]: 1, [R11, R12]: 1, [R6, R10]: 1, [R6, R11]: 1, [R6, R12]: 1, [R6, R7]: 1, [R6, R8]: 1, [R7, R12]: 1, [R7, R8]: 1, [R8, R10]: 1, [R8, R11]: 1 | 1 | 0 | 0 |
| real4__2026-10-19-add-version-command_real | 1 | nothing expected | [R1, R12]: 1, [R1, R3]: 1, [R11, R12]: 1, [R3, R4]: 1, [R5, R8]: 1, [R6, R11]: 1, [R6, R12]: 1, [R6, R8]: 1, [R8, R11]: 1 | 0 | 0 | 0 |
| real5__2025-08-19-add-interactive-show-command_planted | 1 | [R10, R12]: 1/1 | [R11, R12]: 1, [R2, R3]: 1, [R3, R4]: 1, [R8, R12]: 1 | 2 | 0 | 0 |
| real5__2025-08-19-add-interactive-show-command_real | 1 | nothing expected | [R2, R3]: 1, [R3, R4]: 1 | 1 | 0 | 0 |
| real5__2025-12-20-add-global-config-dir_planted | 1 | [R2, R12]: 0/1 | [R5, R7]: 1, [R5, R8]: 1, [R6, R11]: 1 | 0 | 0 | 0 |
| real5__2025-12-20-add-global-config-dir_real | 1 | nothing expected | [R5, R7]: 1, [R5, R8]: 1, [R6, R11]: 1 | 2 | 0 | 0 |
| real5__2025-12-28-add-instruction-loader_planted | 1 | [R2, R14]: 1/1 | none | 0 | 0 | 0 |
| real5__2025-12-28-add-instruction-loader_real | 1 | nothing expected | none | 0 | 0 | 0 |
| real5__2026-01-07-add-nix-flake-support_planted | 1 | [R9, R13]: 1/1 | [R10, R13]: 1 | 0 | 0 | 0 |
| real5__2026-01-07-add-nix-flake-support_real | 1 | nothing expected | none | 0 | 0 | 0 |
| real5__2026-01-09-add-flake-update-script_planted | 1 | [R5, R14]: 1/1 | [R1, R2]: 1 | 1 | 0 | 0 |
| real5__2026-01-09-add-flake-update-script_real | 1 | nothing expected | [R2, R8]: 1 | 1 | 0 | 0 |
| real5__2026-01-15-add-nix-ci-validation_planted | 1 | [R2, R14]: 0/1 | none | 0 | 0 | 0 |
| real5__2026-01-15-add-nix-ci-validation_real | 1 | nothing expected | none | 0 | 0 | 0 |
| real5__2026-02-17-project-local-schemas_planted | 1 | [R5, R14]: 1/1 | none | 3 | 0 | 0 |
| real5__2026-02-17-project-local-schemas_real | 1 | nothing expected | none | 3 | 0 | 0 |
| real5__2026-02-17-schema-management-cli_planted | 1 | [R24, R35]: 0/1 | [R12, R35]: 1, [R14, R16]: 1, [R17, R19]: 1, [R18, R19]: 1, [R25, R35]: 1, [R26, R35]: 1, [R30, R35]: 1, [R31, R35]: 1, [R38, R41]: 1, [R41, R45]: 1 | 2 | 0 | 0 |
| real5__2026-02-17-schema-management-cli_real | 1 | nothing expected | [R1, R25, R44]: 1, [R1, R30, R44]: 1, [R1, R31, R44]: 1, [R1, R4, R44]: 1, [R11, R12, R44]: 1, [R11, R13, R44]: 1, [R11, R25, R44]: 1, [R11, R30, R44]: 1, [R11, R31, R44]: 1, [R11, R38]: 1, [R14, R16]: 1, [R17, R19]: 1, [R18, R19]: 1, [R2, R19]: 1, [R36, R40]: 1, [R40, R41]: 1, [R40, R44]: 1 | 1 | 0 | 0 |
