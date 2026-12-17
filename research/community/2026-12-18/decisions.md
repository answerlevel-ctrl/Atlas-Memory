# Synthetic Research Community — 2026-12-18

## 실행 식별
- Date: 2026-12-18
- Cohort target: 10,000 synthetic persons
- Schema/seed version: not yet implemented
- Stable researcher_id ↔ guest_id ↔ reader_id mapping: not present in repository
- Registered roster rows: 0 verified
- Tasks assigned to individual synthetic researchers: 0
- Individual research executions: 0
- Actual analysis sessions: 1 single-model session
- Independent human/AI reviewers: 0

## Field plan (proposed allocation only; not instantiated)
분야 배분은 물리·화학·생물·신경과학·재료·반도체·에너지·컴퓨터과학·AI·수학·환경·계측·공학·과학사 및 교차 분야를 포함해야 한다. 오늘은 실제 인원 분포를 만들거나 배정하지 않았으므로 비율·인원수를 보고하지 않는다. 투자/문학 취향은 과학 전문성의 대리변수로 쓰지 않는다.

## Today's selected question
Can descriptor-guided Lewis-base coordination control perovskite crystallization robustly across independent CIGS substrate lots?

Source: Zhang et al., Nature (2026-12-17), https://doi.org/10.1038/s41586-026-11536-x

## Task status
- Literature review: completed by one model-based session, limited to article abstract and supplementary-material listing.
- Experimental design: drafted, not executed.
- Statistical power calculation: not done; requires pilot variance.
- Independent replication: not done.
- Safety review: preliminary only; lead precursor and solvent handling require professional facilities and waste controls.

## Adversarial review roles (not independent reviewers)
1. Materials/interface chemistry: split surface morphology and surface chemistry descriptors; avoid a single opaque score.
2. Statistics/methods: split data by substrate lot; hold out independent lots; predefine endpoints and power analysis.
3. Manufacturing/reliability: distinguish 1,000-hour MPP stability from outdoor module lifetime, humidity/UV/thermal cycling and scale-up.

All three roles were generated within one model session. Do not count them as independent peer review or use them to calculate reviewer agreement.

## Decision
Accepted as a literature-based research proposal after minor revisions. Not a discovery, experimental result, peer-reviewed manuscript or journal submission.

## Next steps
Implement a synthetic roster schema and deterministic IDs; add append-only task/review ledgers; only report per-person participation after actual task execution is evidenced.
