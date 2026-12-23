# Architecture

```mermaid
flowchart LR
    D[Readings: type, temperatures, speed, torque, tool wear] --> F[Add temperature gap, power, strain]
    F --> T[300 boosted trees]
    T --> P[Risk]
    P --> A{Above the alarm level?}
    A -- yes --> I[Inspect, with the reading that drives the risk]
    D --> W[Drift check against the training profile]
```

**Features from physics.** Power is torque times angular speed. Strain is torque times tool wear. Both can be computed by any controller, and they matter more to the model than any raw reading.

**The alarm level comes from cost.** It is the level with the lowest total cost on held-out runs, so it moves when the cost of a breakdown changes.

**One model, two runtimes.** The trees are exported to JSON. Python and the page walk them the same way, and a test compares the scores of 300 runs to nine decimal places.

**Reasons by counterfactual.** For each run, each reading is set to a typical value in turn. The reading whose change lowers the risk most is named as the reason. This is simple and always consistent with the model, but it looks at one reading at a time.
