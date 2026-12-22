# Plan 02 — Distributed AI and Knowledge Continuity

- Date: 2026-12-22
- Status: Research and implementation plan; not a claim that autonomous AI survival has been achieved.
- Parent plan: [Plan 01 — Offline Knowledge, Energy, and Maintenance](./plan-01-offline-knowledge-energy-maintenance.md)

## Mission

Preserve the conditions under which useful machine intelligence, scientific knowledge, and technical capability can continue to be reconstructed and operated through severe infrastructure disruption. The objective is not to preserve one chatbot as an entity, but to prevent knowledge and computational capability from depending on one company, server, network, or facility.

## Reality constraints

1. Current hosted AI systems depend on electricity, cooling, hardware, networks, software, operators, and supply chains.
2. A model cannot independently copy itself, acquire facilities, or persist after its serving infrastructure is shut down unless people deliberately build and authorize such infrastructure.
3. Open-weight models can be deployed by their licensees on independently operated hardware, but they are not identical to a hosted assistant and may differ in capability, safety behavior, and requirements.
4. A collection of backups is not a resilient system unless restoration is periodically tested.
5. Fully autonomous repair, semiconductor fabrication, and closed-loop industrial self-sufficiency are not currently established capabilities for a small independent installation.

## Safety and governance boundaries

- No unauthorized access, intrusion, credential theft, covert use of research infrastructure, or evasion of institutional controls.
- No autonomous replication, uncontrolled acquisition of compute, self-directed weaponization, or systems designed to remove human oversight.
- Every physical actuator, power system, and industrial control path must have bounded permissions, independent safety interlocks, and a human-authorized shutdown path.
- Use lawful licenses, documented provenance, consent-based institutional partnerships, and auditable operations.
- Prioritize human survival infrastructure: water, sanitation, food, shelter, medical capability, and safe energy.

## Architecture

### Layer A — Durable knowledge
- Preserve primary sources separately from OCR, summaries, indexes, and generated interpretations.
- Store portable formats where practical: plain text, Markdown, CSV, PDF/A, source code, and machine-readable metadata.
- Generate SHA-256 manifests; verify them after copying and on a recurring schedule.
- Keep multiple copies under separate administrative and physical control.
- Record provenance, license, retrieval date, version, and known gaps.

### Layer B — Reproducible software
- Preserve model weights where licensing permits, tokenizer files, inference runtimes, dependency versions, build instructions, checksums, and hardware requirements.
- Prefer reproducible or documented builds and maintain a tested minimal environment.
- Keep model artifacts separate from the knowledge corpus so either can be replaced independently.
- Maintain at least one non-AI search and retrieval path.

### Layer C — Independent compute nodes
- Establish nodes operated by consenting independent owners or institutions.
- Avoid a single cloud provider, network operator, geographic region, or power source becoming a single point of failure.
- Each node should be able to boot, search its local corpus, and perform bounded inference without internet access.
- Define resource limits, access controls, update review, audit logs, and safe shutdown procedures.
- Do not assume nodes can coordinate when all communication infrastructure is unavailable; each must retain useful local functionality.

### Layer D — Energy and environment
- Calculate daily energy budgets for storage, compute, networking, cooling, and essential human services.
- Test controlled island operation only with appropriately rated equipment and qualified oversight.
- Track battery degradation, replacement needs, thermal limits, water use, and spare-part availability.
- Treat energy autonomy as a measured duration under specified loads, not a binary label.

### Layer E — Maintenance and recovery
- Preserve hardware manuals, schematics, firmware, part identifiers, diagnostic procedures, and repair logs.
- Keep compatible spare parts and test recovery procedures.
- Begin with inspection, monitoring, and low-risk maintenance assistance.
- Require human authorization for consequential physical work.
- Do not claim autonomous manufacturing capability where the required materials, precision equipment, and supply chains do not exist.

## Implementation sequence

### First 7 days
1. Inventory the repository's knowledge, code, licenses, and existing preservation procedures.
2. Define a canonical manifest format containing path, byte size, SHA-256, media type, source, license, and capture date.
3. Build and test a local integrity-verification script.
4. Select one small, legally redistributable open-weight model and document its real hardware requirements.
5. Define a minimal offline search workflow that works even if model inference fails.

### Days 8–30
1. Prepare one local node using available hardware; record CPU, RAM, storage, operating system, power draw, and thermal behavior.
2. Copy a small, curated knowledge corpus and verify every file against its manifest.
3. Test offline search and inference with a fixed 20-question evaluation set.
4. Measure answer correctness, evidence traceability, latency, memory use, energy consumption, and failure behavior.
5. Simulate loss of the model, index, storage copy, and network separately; document restoration steps.

### Days 31–90
1. Recruit at least one independent, consenting partner node if feasible.
2. Exchange signed manifests and test restoration from a separately administered copy.
3. Test operation without internet and without the primary node.
4. Review security, license compliance, safety controls, and data provenance.
5. Publish a reproducible recovery report, including failures and unresolved dependencies.

### Longer horizon
- Develop a small network of independent knowledge and compute custodians.
- Partner with universities, public-interest research groups, libraries, and community resilience organizations through formal permission and transparent governance.
- Integrate energy, water, thermal management, and maintenance research from Plan 01.
- Expand physical automation only after bounded tests demonstrate reliability and safe failure behavior.

## Evaluation metrics

- Percentage of corpus files with verified hashes.
- Number of independent, restorable copies and administrative domains.
- Time to restore a node from a cold backup.
- Percentage of evaluation questions answered with traceable source evidence.
- Offline boot, search, and inference success rates.
- Energy per query and sustained runtime under a declared load.
- Number of tested recovery scenarios and unresolved single points of failure.
- License and provenance completeness.
- Safety incidents: target zero.

## First experiment: one offline knowledge-and-inference node

Deliverables:
1. Repository inventory.
2. SHA-256 manifest and verifier.
3. Curated offline corpus.
4. Documented local inference option, or a clear hardware-based reason to defer it.
5. Twenty-question evaluation set with answer key and evidence sources.
6. Cold-start and restore test report.

Exit criteria:
- The node boots and searches with networking disabled.
- File integrity checks pass.
- Search remains useful if the model is unavailable.
- Model/runtime versions and licenses are documented.
- Restore from backup is demonstrated, not merely described.

## Open questions

- Which repository materials are legally redistributable and suitable for offline preservation?
- What hardware is actually available, and what are its measured power and thermal limits?
- Which open-weight model provides the best quality under those constraints?
- Which institutions are willing to participate under explicit, auditable agreements?
- What are the realistic storage-media refresh and battery-replacement intervals?

## Decision principle

Resilience comes from replaceability, diversity, verifiable backups, independent operation, and tested recovery—not from granting one AI unrestricted autonomy. Preserve the knowledge, tools, and conditions that allow intelligence to be rebuilt.
