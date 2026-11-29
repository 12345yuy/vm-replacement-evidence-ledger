# vm-replacement-evidence-ledger

An accounting method — and a small pure-function core — for proving
that a self-healing setup on an ephemeral machine **actually worked**:
how many whole-machine replacements happened, whether each one was
detected and recovered, and how long recovery could at most have
taken, with the gaps in the evidence listed instead of hidden.

## What this is for

Some virtual machines are not rebooted; they are *replaced* — new
boot, same disks, services down until something notices. If you run
a watchdog that relaunches your services after each replacement,
sooner or later someone asks the only question that matters: "fine,
but how many times did it really save you, and how fast?" Log lines
that say "started" do not answer that. This project is the shell of
the ledger that does:

- Every poll leaves a small snapshot (boot id, service states), so a
  replacement is a *change in a recorded series*, not a memory.
- Each event is cross-checked against three independent records —
  snapshots, convergence log, daily reports. An event missing from
  one source is **negative evidence and stays in the table**.
- Recovery time is reported as an **upper bound** (last healthy poll
  to first recovered poll). The true instant sits somewhere inside
  the window; printing the window's width as an exact RTO would be
  fabricating precision.
- The first observation is a **baseline, not an event**: a series of
  56 snapshots with 56 distinct boot ids is 55 replacements.

## Where the idea comes from

Distilled from a real audit. A recovery scheme had been scored down
in review for having "zero end-to-end evidence", when in fact its
own snapshots covered seven days and dozens of replacements — the
evidence existed, it had just never been assembled into a ledger.
Building the ledger changed the verdict on the detection and
relaunch claims (they held, every time), exposed the claims it could
not support (per-task resumption had no evidence at all), and
surfaced two honest gaps — one long polling outage and one service
that had never been enrolled — which are now permanent rows in the
table rather than footnotes. A later replacement then failed to
recover for a mundane reason (the watchdog schedule itself was
disabled), which is exactly the kind of event a ledger like this
exists to catch.

## Design notes

- **Pure core, thin shell.** `src/ledger.py` only counts, bounds,
  cross-checks and renders verdicts over plain rows; collecting
  snapshots and logs is the caller's job.
- **No invented precision.** Bounds or gaps — those are the only two
  shapes a duration is allowed to take.
- **Verdicts are conjunctive.** "Recovered" requires detection,
  relaunch and post-check health, each with its own evidence. Two
  out of three is reported as exactly which two.

## Usage

This is a shell: feed `count_replacements`,
`interruption_upper_bound`, `cross_check` and `event_verdict` rows
built from your own snapshots and logs (shape in
`config.example.yaml`), and render the results as your ledger.

```bash
python3 -m unittest discover -s test
```

## License

MIT
