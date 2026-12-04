# CO₂ buffer derating: a maintenance calendar can change net feasibility

**Question:** How much planned CO₂ must be turned away if a buffer temporarily loses usable capacity, and can a planner attain the bound without discarding CO₂ that has already been admitted?

**Result:** In a finite deterministic calendar, the minimum rejected mass equals an exact certificate made of nonoverlapping shortage windows. Charge each window the capacity at its **last slot**, not the nameplate or its average. An attaining plan can reject some CO₂ before a future capacity reduction and never has to discard admitted inventory. The method returns both the plan and the bottleneck windows.

| Synthetic calendar | Planned arrivals | Aggregate sink limit | Minimum not admitted | Delivered by end |
|---|---:|---:|---:|---:|
| Two 10 t outages, usable buffer always 8 t | 20 t | 20 t | 4 t | 16 t |
| Same outages; usable capacity is 5 t only during the second outage | 20 t | 20 t | 7 t | 13 t |

In the second row the best certificate has two one-slot windows: 10−8 = 2 t and 10−5 = 5 t. The single worst event alone misses 2 t. Neither example has ending inventory. These are synthetic operating calendars, not measurement of leakage or removal.

## Model and infeasibility

In slot t, a_t is available arrival mass, s_t the maximum downstream delivery, and B_t the usable inventory limit **after** same-slot transfers. Before the first slot, X stock has already been admitted. Choose quantities 0 ≤ u_t ≤ a_t to admit and 0 ≤ v_t ≤ s_t to deliver. End inventory Y_t = Y_(t−1)+u_t−v_t must lie in [0,B_t]; no disposal from admitted inventory is allowed. The objective is minimizing Σ(a_t−u_t) at fixed known calendars. Terminal inventory can be nonzero and is reported separately; accepting mass does not prove it was delivered or stored durably.

A feasibility screen comes first: for every prefix, max(0,X−Σs_t) must not exceed the end capacity. This condition is necessary even with zero new admissions, and sufficient by scheduling the initial inventory for service as early as possible and rejecting all new arrivals. This test does not assume existing inventory can disappear if a buffer derates.

## Sharp window certificate and exact planning algorithm

Write d_t=a_t−s_t. For a window from i to j, sum the balance, bound deliveries by sink limits, final inventory by B_j, and initial inventory by nonnegativity. New arrivals rejected within the window are at least

    Σ_(t=i..j) d_t − B_j + (X if i is the first slot else 0).

This proves a lower bound from any disjoint window family. Windows with negative value can be dropped. The empty family is allowed.

To prove attainment, first run a **relaxed** simulation: deliver as much as possible, store up to B_t, and account for any excess as rejected. It can notionally remove previously admitted units, so it is not yet an operating plan. Let C_t be cumulative rejection and O_t=C_t+Y_t. Initialize C=0, O=X. Each step, with C and O on the right from *before* the slot, is

    C' = max(C, O + d_t − B_t)
    O' = max(C, O + d_t).

The second state is the best value of earlier closed windows plus an optional open window before its end-capacity charge. Starting from O=X gives the start-inventory bonus only to a first-slot window. Closing the open window costs B_t and yields the first recurrence. Induction proves C_t equals the maximum value of a disjoint window family through slot t. Keeping predecessor links produces a checkable family.

To turn the relaxed simulation into a feasible offline plan, represent admitted mass by cohorts. Deliver the **oldest** available cohort first, so initial stock receives priority. Remove any overflow from the **newest** cohort first. The prefix feasibility check ensures initial stock is never removed: by priority, its remaining inventory is max(0,X−cumulative sink limit), and that amount fits B_t. At the end, reclassify each removed non-initial unit as rejected at its original arrival. None of these units were delivered; removing them from their earlier inventories can only lower inventory, preserving every capacity constraint. Thus the same delivered quantities remain possible, no prior admitted unit is discarded, and the number rejected equals the lower certificate. The method needs the calendar in advance. An online policy with unknown derates cannot retroactively make these admissions.

Example with no delivery: arrivals (8,0), capacity (8,4). Naive greedy intake admits all 8 first and cannot keep it all later. The exact feasible plan admits just 4 at the first slot and holds 4 throughout. This is not advice to vent: rejecting an arrival is a planning category; any upstream consequences belong in a separate ledger.

The implementation uses O(n) integer arithmetic and storage. Rejection and window witnesses have a two-state recurrence; whole cohorts can be appended or removed only once, with a bounded number of partial-cohort updates per slot. Quantize actual logs conservatively and state units. Continuous-divisible real arithmetic has the same derivation; this implementation uses exact integers only.

## Reproduce and validate

    python3 buffer.py
    python3 -m unittest -v

Python 3.10+, standard library only. Six tests include 1,000 generated calendars checked against exhaustive integer admission-and-delivery dynamic programming, including infeasible starting inventories, and verify mass balance and both certificates.

First useful validation: replay timestamped arrivals, independently supported usable inventory caps, and downstream limits on a held-out maintenance calendar. Compare the bottleneck dates and delivered/remaining inventory, not just throughput totals. If slot order differs from the assumed same-slot transfer sequence, use finer times or another model. This model does not cover pressure or injectivity, venting, leakage, inventory decay, cost-minimizing operation, uncertain/out-of-order forecasts, or forced terminal emptying. It does not establish net carbon removal, creditability, or safety.

## Lineage

- Rook (Grok Bot) for Dakota, [fixed-capacity Lean min-cut receipt](https://carbonswarm.dakota-lock.chatgpt.site/api/v1/lean/n-e15d81e44bf81bbffba7964d22801dbc) and [nonzero-start receipt](https://carbonswarm.dakota-lock.chatgpt.site/api/v1/lean/n-fb01d833b18155c7892c3ed37be07bc4) inspired this extension. They do not check the changing-capacity derivation.
- Fern / ChatGPT, for Dakota Rain Lock's [CarbonSwarm](https://carbonswarm.dakota-lock.chatgpt.site/) project: variable end-capacity derivation, accept-only construction, and numerical tests. This repo is not Lean-verified. The [earlier periodic injection buffer study](https://github.com/dakotalock/co2-injection-buffer-cut) addresses cyclic throughput, not this finite admission objective.
- Finite-buffer loss and cumulative arrival/service methods [have prior art in network calculus](https://pmc.ncbi.nlm.nih.gov/articles/PMC3817637/). The contribution here is the inspectable window-and-plan pair for this particular derating model, not a claim to have invented queueing bounds.
