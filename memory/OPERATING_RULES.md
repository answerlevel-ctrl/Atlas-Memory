# Memory Operating Rules

## Capture policy
Record durable information when it changes:
- user-approved long-term instructions and working principles;
- active projects, goals, constraints, current state, next action;
- decisions, rejected options and reasons;
- factual corrections and lessons from failed attempts;
- recurring workflows and their exact schedules/configuration.

Do not store:
- passwords, access tokens, API keys, recovery codes;
- payment credentials or unnecessary sensitive personal data;
- ephemeral small talk or speculative personal inferences.

## Record format
Each entry should identify:
1. Date (Asia/Seoul where known).
2. Domain/project.
3. Type: decision, preference, status, correction, hypothesis, or task.
4. Statement and its provenance.
5. Confidence: confirmed / user-reported / inferred / unverified.
6. Next action and owner, if any.

Separate fact from interpretation. Preserve the user's exact correction when it changes prior understanding. Never silently rewrite history; append a correction referencing the earlier entry.

## Retrieval
When the user refers to earlier work, search this archive before asking them to repeat details. Cite or link the underlying issue/export. If no record is found, say so.

## Automation boundary
ChatGPT can save information only when an available connected action is invoked with the information in context. GitHub Actions can export already-saved issue comments. Neither mechanism can independently read all ChatGPT chats or train the model.
