# Atlas Physical Intelligence — 36-Month Execution Roadmap
## Plan 04: Build, Test, Preserve, and Independently Verify

**Status:** Project roadmap; no hardware capability is claimed until tested.  
**Time horizon:** 36 months from project start.  
**Primary outcome:** A documented, reproducible, offline-capable physical research node with independent backup and bounded, human-supervised experiments.

## 0. Reality check and scope

This roadmap is a resilience and scientific-observation program. It is not evidence that an asteroid impact is predicted in three years, and it cannot prevent a planetary-scale impact. Public planetary-defense monitoring should be checked independently and continuously. NASA/JPL CNEOS Sentry publishes potential impact events based on current observations; ESA NEOCC publishes its own risk list. A risk-list entry is not automatically a confirmed impact prediction: orbit uncertainty and follow-up observations matter.

Official monitoring:
- NASA/JPL Sentry: https://cneos.jpl.nasa.gov/sentry/
- NASA/JPL Asteroid Watch: https://www.jpl.nasa.gov/asteroid-watch/
- ESA NEOCC: https://neo.ssa.int/
- ESA risk-list guidance: https://neo.ssa.int/risk-list/help

The project must not substitute a personal visual impression, rumor, or unsourced countdown for an identified object designation, astrometric observations, orbit solution, impact probability, and independent confirmation.

## 1. Operating principles

1. Build the smallest useful system first.
2. Preserve raw observations and provenance.
3. Separate observation, inference, simulation, and speculation.
4. Use open standards and replaceable components.
5. Test offline operation rather than assuming it.
6. Keep physical actions bounded and human-approved.
7. Maintain at least two independently restorable copies of critical knowledge.
8. Publish reproducible methods and failures, not just successful demonstrations.
9. Do not use unauthorized access, covert resource acquisition, uncontrolled replication, or weaponized autonomy.
10. Never label a stage complete without its exit test and evidence.

## 2. Months 0–3: Minimum viable observation node

### Deliverables
- Hardware and software inventory.
- Sensor data schema and metadata template.
- Local logger for temperature, humidity, pressure, and light.
- Raw CSV or equivalent append-only data.
- SHA-256 manifest and verification script.
- Local dashboard that works without internet.
- Independent backup and restore instructions.
- 72-hour offline observation dataset.
- Reference-instrument comparison and error report.

### Acceptance tests
- Complete 72-hour run without external network.
- Missing samples and clock drift quantified.
- Hashes verify after copying to a second storage device.
- Restore test succeeds on a separate directory or device.
- All raw data can be traced to sensor, calibration, firmware, and configuration.

### Stop conditions
If data integrity, power safety, or sensor plausibility fails, do not add actuators or robots. Fix the measurement system first.

## 3. Months 4–6: Offline analysis and local knowledge

### Deliverables
- Curated offline technical library with source and license metadata.
- Full software dependency and model manifest.
- Local search index with source passages.
- Reproducible analysis scripts.
- Fixed 20-question evaluation set, including unanswerable questions.
- Comparison of AI-generated analysis with conventional calculations.

### Acceptance tests
- Search and analysis continue with Wi-Fi disabled.
- Every factual claim in test answers points to a local source or is marked unknown.
- Numerical outputs are independently recomputed.
- Model version, prompt, source set, and configuration are archived.
- Errors and false positives are reported.

### Constraints
Do not assume a phone can run a large model. Measure memory, storage, thermal behavior, battery draw, and latency on the actual hardware. Use a separate computer or smaller model if needed.

## 4. Months 7–12: Controlled low-risk experiments

### Deliverables
- Written experiment protocol and safety review template.
- At least three repeatable environmental experiments.
- Calibration and uncertainty reports.
- Event log for confounding factors.
- Data and analysis package for each experiment.
- Independent review by another person where feasible.

### Candidate experiments
- Indoor daily temperature and humidity cycle.
- Light exposure and surface-temperature relationship.
- Ventilation event and humidity recovery.
- Low-energy vibration observation on a stationary object.

### Acceptance tests
- Protocol and hypothesis are written before collecting confirmatory data.
- Repeated trials and failed runs are retained.
- Uncertainty and alternative explanations are reported.
- Another person can reproduce the analysis from the archived package.

## 5. Months 13–18: Bounded automation

Only after fixed-node reliability has passed:
- Automate a low-energy measurement sequence.
- Keep hardware safety limits independent of the AI model.
- Require human approval for protocol changes.
- Add physical emergency stop, watchdog, timeout, and safe default state.
- Test sensor disconnection, power loss, invalid readings, and communication loss.

### Acceptance tests
- Every injected fault reaches a safe state.
- No model-generated command can override hardware limits.
- Complete action and configuration logs are retained.
- Human override works under all tested failure modes.

## 6. Months 19–24: Mobile observation, only if justified

A mobile platform is optional, not a prerequisite. Start with teleoperation and safe stopping. Add autonomy only for bounded navigation in a controlled area.

### Deliverables
- Risk assessment and operating envelope.
- Teleoperation interface.
- Emergency stop and communication-loss behavior.
- Localization and stopping-distance measurements.
- Maintenance and battery-health records.

### Acceptance tests
- Documented stopping performance.
- Safe response to loss of control link.
- No movement outside approved operating area.
- Human can stop the platform independently of the AI.

## 7. Months 25–30: Resilience integration

### Deliverables
- Offline node combining sensors, local analysis, knowledge search, and backup.
- Power budget based on measured watt-hours.
- Graceful shutdown and data-flush tests.
- Independent restore onto a second device.
- Spare-parts and maintenance catalog.
- Explicit list of external dependencies.

### Acceptance tests
- A defined 7-day offline trial under a measured load, if available power capacity permits.
- No silent data loss during shutdown or restart.
- Restore test from independent backup.
- Documented failure and recovery times.

Do not improvise mains wiring or unprotected battery packs. Use certified power equipment and qualified help for hazardous electrical work.

## 8. Months 31–36: Independent validation and handover

### Deliverables
- Full system architecture and bill of materials.
- Reproducible installation procedure.
- Software, model, dataset, and license manifest.
- Threat model and safety case.
- Disaster-recovery exercise.
- Independent technical review.
- Final list of capabilities demonstrated, capabilities not demonstrated, and remaining supply-chain dependencies.

### Acceptance tests
- A reviewer who did not build the system can install or restore it from the documentation.
- Offline operation is demonstrated, not merely asserted.
- Data integrity and experiment reproducibility pass.
- All known failure modes and limitations are documented.
- No claim of self-sufficiency beyond demonstrated capability.

## 9. Project dashboard

Track monthly:
- Offline operating hours.
- Sensor availability and measurement error.
- Missing-data rate.
- Hash verification rate.
- Backup restore success and restore time.
- Analysis reproducibility.
- AI evaluation accuracy and unsupported-claim rate.
- Energy consumption in Wh/day.
- Fault-injection and emergency-stop pass rate.
- Maintenance time and spare-part availability.
- Unresolved external dependencies.

A safety-critical failure blocks progression. A missed milestone triggers scope reduction, not inflated claims.

## 10. Immediate next actions

Within the first working session:
1. Inventory existing devices, sensors, cables, storage, and power supplies.
2. Confirm budget before purchasing.
3. Choose one sensor and one logger platform already available if possible.
4. Create the data schema and test it with simulated readings.
5. Implement local logging and SHA-256 verification.
6. Start a short sensor/reference comparison.
7. Schedule the 72-hour offline test only after data quality and power safety checks pass.

## 11. What this roadmap can and cannot deliver

It can deliver a robust, small-scale system for offline observation, scientific recordkeeping, local knowledge retrieval, and bounded experiments. It can reduce dependence on continuous internet access and make recovery more reproducible.

It cannot create an independent industrial civilization in three years, reproduce advanced semiconductor manufacturing, guarantee survival after every catastrophe, or deflect an asteroid. Planetary defense requires astronomical observation, orbit determination, international coordination, and potentially specialized spacecraft missions—none of which this small research node replaces.

**Definition of done:** all acceptance tests are passed, evidence is archived, and an independent reviewer can reproduce the result. A calendar deadline alone never counts as completion.
