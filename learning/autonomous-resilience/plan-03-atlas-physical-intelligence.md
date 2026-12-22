# Atlas Physical Intelligence
## Plan 03 — Physical World Observation, Experimentation, and Resilient Operation

**Status:** Design specification; not yet hardware-validated  
**Purpose:** Build a lawful, bounded, offline-capable research node that observes the physical world, tests hypotheses, preserves evidence, and assists human maintenance.

## 1. Mission and limits

Atlas Physical Intelligence (API) is the physical-world research layer of Atlas-Memory. Its central loop is:

**observe → ask → hypothesize → design → safety review → measure → analyze → preserve → revise.**

The system is not a claim that an AI can survive independently, manufacture a complete industrial base, or prevent a planetary impact. It is a staged engineering program. Every capability must be demonstrated on real hardware before being marked operational.

The first objective is modest and testable: a fixed sensor station that continues collecting trustworthy environmental measurements without internet access, stores raw observations locally, and supports reproducible analysis.

## 2. System architecture

### 2.1 Physical sensing layer

Start with sensors that are inexpensive, low-risk, and independently checkable:
- Temperature and relative humidity.
- Barometric pressure.
- Ambient light.
- Optional sound level or vibration, using privacy-preserving derived measurements rather than retaining speech.
- Optional electrical voltage/current monitoring for the research node itself.

Later additions may include a camera, depth sensor, load cell, or other instruments only when a specific experiment requires them. Cameras and microphones require explicit purpose, access controls, retention limits, and avoidance of recording bystanders.

For every sensor, record: manufacturer and model, serial or local identifier, interface, units, stated accuracy, calibration date and method, sampling interval, firmware, power source, and known failure modes.

### 2.2 Data integrity and provenance

Preserve raw readings separately from cleaned or interpreted data. Each record should include:
- UTC timestamp plus local timezone representation.
- Sensor identifier and calibration version.
- Value, unit, quality flag, and missing-data marker.
- Software version and configuration.
- Experiment identifier and operator approval where applicable.

Use append-only raw logs where practical. Generate SHA-256 hashes for closed data files and maintain a manifest. Never silently overwrite original measurements. Corrections create a new derived file with a documented transformation.

Clock drift must be measured. If internet time is unavailable, use a local real-time clock and document its uncertainty. Synchronize devices only through an explicitly configured trusted local source.

### 2.3 World model

The world model is a collection of measured state, not a substitute for reality. It may represent:
- Sensor locations and coordinate frames.
- Objects or surfaces relevant to a specific experiment.
- Time series and detected changes.
- Physical quantities, units, uncertainty, and causal assumptions.

Every model output must distinguish:
1. Direct observation.
2. Calibrated measurement.
3. Derived estimate.
4. Simulation result.
5. Hypothesis or speculation.

Attach confidence and known limitations. A simulation must never be presented as a physical observation.

### 2.4 Local intelligence and knowledge

The AI layer runs locally when possible and must degrade gracefully:
- Offline searchable technical library.
- Versioned model, tokenizer, runtime, dependencies, and licenses.
- Retrieval of source passages for factual answers.
- Structured experiment proposals and analysis notebooks.
- Human-readable logs of prompts, model versions, sources, and outputs.

A model may suggest a hypothesis or identify anomalies. It cannot certify its own result. Critical calculations should be independently recomputed with conventional software or checked against known references.

### 2.5 Experiment and control layer

Initial experiments are passive. The system observes and analyzes but does not autonomously manipulate hazardous equipment.

A later low-risk automation stage may control a bounded instrument under a fixed protocol. It requires:
- Explicit human approval before a new protocol is enabled.
- Hard limits enforced outside the AI model.
- Physical emergency stop and safe default state.
- Watchdog, timeout, and sensor plausibility checks.
- Complete action log and reproducible configuration.
- Fail-safe behavior on communication loss, invalid readings, overheating, or unexpected motion.

No unrestricted actuator authority, covert operation, access-control bypass, self-replication, or weaponization is part of this project.

## 3. Experimental method

Every experiment begins with a written question and a falsifiable hypothesis. Specify:
- Independent variable.
- Dependent variable.
- Controlled variables.
- Baseline or control condition.
- Sampling interval and duration.
- Expected measurement range.
- Sensor accuracy and likely confounders.
- Stop conditions and safety review.

Change one factor at a time for simple initial tests. Use repeated measurements and report variation rather than selecting only favorable observations. Preserve failed runs.

The analysis must report raw data availability, exclusions, missing values, uncertainty, and whether the result supports, weakens, or fails to distinguish the hypothesis.

## 4. Staged implementation

### Stage 0 — Desktop simulation and safety design
- Define data schema, file naming, units, and manifest format.
- Create a simulated dataset and test ingestion, analysis, export, and hash verification.
- Write a hazard checklist and emergency-stop requirements before connecting actuators.

**Exit criteria:** A clean end-to-end simulated run can be reproduced from documented inputs.

### Stage 1 — Fixed environmental observation node
- Connect temperature, humidity, pressure, and light sensors to a microcontroller or small computer.
- Log readings locally at a defined interval.
- Display status on a local dashboard.
- Continue recording with Wi-Fi and internet disconnected.
- Compare at least one sensor against an independent reference instrument.

**Exit criteria:** A 72-hour offline logging trial completes; data gaps, clock drift, sensor error, power use, and recovery behavior are documented.

### Stage 2 — AI-assisted interpretation
- Import the verified time series into an offline analysis environment.
- Ask the model to identify patterns and propose testable explanations.
- Require cited measurements and code for every quantitative claim.
- Evaluate against at least 20 predefined questions, including questions whose answer is “insufficient data.”

**Exit criteria:** The evaluation set, errors, false positives, and reproducible analysis are archived. No autonomous physical action is enabled.

### Stage 3 — Bounded low-risk experiment automation
- Automate only a well-characterized, low-energy experiment such as light exposure and surface-temperature observation.
- Use a fixed protocol and independent hardware limits.
- Require human approval for configuration changes.
- Test power loss, sensor disconnection, implausible readings, and emergency stop.

**Exit criteria:** Repeated trials produce documented results and all fault-injection tests reach a safe state.

### Stage 4 — Mobile observation and manipulation assistance
- Consider a small wheeled platform only after fixed-node reliability is demonstrated.
- Begin with teleoperation and obstacle-aware stop behavior.
- Add manipulation only for low-force, low-risk tasks with physical limits.
- Keep navigation and motion safety independent of language-model output.

**Exit criteria:** Controlled trials document localization error, stopping distance, communication-loss behavior, and human override.

### Stage 5 — Integrated resilient research node
- Combine local knowledge, sensing, analysis, power monitoring, backup, and maintenance records.
- Test operation with external network disconnected.
- Test restore from backup on a separate device.
- Document every dependency that still requires external manufacturing, replacement parts, or human expertise.

**Exit criteria:** A defined-duration offline operation and full restore test pass. Remaining external dependencies are explicitly listed, not hidden.

## 5. First experiment: daily environmental cycle

**Question:** How do indoor temperature and humidity change over a day, and how are those changes associated with light exposure?

**Setup:** Place a temperature/humidity sensor away from direct sunlight, windows, heaters, and ventilation outlets. Place a light sensor nearby. Record placement and room conditions. Use a second thermometer/hygrometer as a spot-check reference.

**Protocol:**
1. Record sensor identity, units, calibration status, location, and clock.
2. Sample at a fixed interval, for example once per minute.
3. Log for at least 72 hours without relying on internet connectivity.
4. Preserve the raw file and compute its SHA-256 hash.
5. Plot temperature, humidity, and light against time.
6. Mark door/window opening, heating, cooking, and other known disturbances in a separate event log.
7. State which relationships are correlations only. Do not infer causation from a single observational run.
8. Repeat under a changed, documented condition if a causal test is needed.

**Deliverables:** Raw CSV, metadata JSON, calibration note, analysis notebook or script, plots, hash manifest, and a short report including limitations.

## 6. Power and offline operation

Measure actual consumption rather than estimating from component labels. Record average and peak watts, daily watt-hours, battery capacity, conversion losses, and low-voltage shutdown behavior.

For a first node, prioritize:
- A stable certified power supply.
- Safe battery management and over-current protection.
- Graceful shutdown and data flush.
- Local storage with a second independent backup.
- Clear indication of remaining runtime.

Do not build improvised mains wiring or unprotected battery packs. Any mains or high-energy battery work requires qualified supervision and compliant equipment.

## 7. Maintenance and repair assistance

Begin with diagnosis and documentation, not autonomous repair:
- Monitor temperature, supply voltage, storage health, fan status, and sensor plausibility.
- Maintain a bill of materials, wiring diagram, firmware version, and replacement procedure.
- Keep a maintenance log with symptom, diagnosis, action, parts, and post-repair test.
- Store approved spare parts and vendor-independent documentation where possible.

The system may recommend a maintenance action. A person approves and performs physical work. Repairs involving mains electricity, high voltage, pressurized systems, hazardous chemicals, or dangerous machinery are outside the initial project.

## 8. Evaluation metrics

| Area | Metric |
|---|---|
| Sensor quality | Error against reference, drift, calibration age |
| Data integrity | Missing samples, hash verification success |
| Time | Clock offset and drift |
| Offline capability | Hours operating with all external networking disabled |
| AI analysis | Accuracy on a fixed 20-question evaluation set |
| Reproducibility | Fraction of analyses reproducible from archived inputs |
| Experiment quality | Repeated-run variance and documented confounders |
| Safety | Emergency-stop success and unsafe-action count |
| Resilience | Restore time from independent backup |
| Energy | Measured Wh/day and runtime under defined load |
| Maintainability | Time to diagnose and restore a documented fault |

A safety failure blocks progression to the next stage, regardless of other scores.

## 9. First 30 days

**Days 1–3:** Inventory available hardware, storage, software, and power. Confirm actual budget and device constraints. Define the data schema and experiment log.

**Days 4–7:** Implement local logging with simulated input first. Add timestamp checks, missing-data handling, file rotation, and SHA-256 manifests.

**Days 8–14:** Connect one or two low-risk sensors. Compare readings with a reference. Run a 24-hour trial and correct data-quality problems.

**Days 15–21:** Run the 72-hour offline environmental experiment. Disconnect internet access deliberately and verify that collection continues.

**Days 22–30:** Analyze the dataset offline. Evaluate 20 questions. Archive raw data, derived data, code, configuration, report, and hashes. Decide whether the node is ready for Stage 2.

## 10. Dependencies and honest limits

This project still depends on manufactured sensors, processors, storage media, batteries, replacement parts, and human expertise. A local node is not industrial self-sufficiency. A robot cannot indefinitely reproduce semiconductors, precision optics, medicines, or its own supply chain merely because it has a model and a manipulator.

The system's practical resilience comes from reducing single points of failure, preserving repair knowledge, using standard interfaces, documenting dependencies, and testing recovery. It does not come from claiming unlimited autonomy.

## 11. Immediate build decision

Do not buy a large robot or expensive laboratory equipment first. Begin with the smallest sensor-and-logging node that can produce trustworthy data offline. Select exact hardware only after inventorying what is already available and setting a budget.

**First milestone:** one fixed environmental sensor node, 72-hour offline dataset, reproducible analysis, and verified backup.

**Definition of done for this plan:** the design is documented. The project itself is not considered hardware-complete until the milestone is run on physical equipment and its evidence is archived.
