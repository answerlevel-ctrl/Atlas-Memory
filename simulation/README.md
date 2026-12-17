The world is persistent and spatial, but this is still an early simulation kernel:
it does not yet model realistic road networks, pathfinding, individual household
economics, full conversational language, or calibrated real-world behavior.
The world is persistent and spatial, but this is still an early simulation kernel:
it does not yet model realistic road networks, pathfinding, individual household
economics, full conversational language, or calibrated real-world behavior.

## Life Systems v3 (new, modular foundation)

`life_systems.py` adds deterministic, independently testable rules for:
- Monthly household budgets with essential, housing, transport, debt-service,
  discretionary, savings, and deficit categories.
- Employment interruption and financial-strain propagation.
- Bounded needs changes from sleep, work, study, meals, and social contact.
- Slow relationship drift rather than instant friendship from one interaction.
- Coarse life-stage transitions and explicit synthetic macroeconomic shocks.

These are pure functions and are not yet wired into the v2 SQLite event loop.
The next integration step is to persist monthly budget events and apply them at
calendar boundaries, then add household-level shared costs and employment changes.
The budget parameters are illustrative assumptions, not calibrated Korean
household statistics. All outputs remain synthetic.
