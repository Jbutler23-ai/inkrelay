# Inkrelay

A replicated document engine for an offline vector editor. The goal is to merge edits made by disconnected peers while keeping groups, layers, transforms and undo consistent.

The starter only merges local JSON logs containing rectangle writes and deletions. Each rectangle uses one register ordered by logical clock, then actor ID. A write replaces the whole rectangle. It does not combine concurrent changes to separate coordinates.

## Run

Use Python 3.11 or newer from this folder. No runtime dependencies are needed.

```sh
python -m inkrelay examples/replicas.json
python -m unittest discover -s tests -v
```

The example has two fictional peers writing the same rectangle. Actor `b` wins their equal clock tie. The result has `box` at `(0, 7)` and a separate `guide` rectangle.

## Merge rules

- Each `(clock, actor)` identifies one immutable operation across the whole document. Reusing it with different content is an error.
- Duplicate delivery has no effect. Clock order does not mean wall clock order.
- A null value deletes a shape. The operation stays in the log, so a write ordered before it cannot resurrect it. Any write ordered after the deletion recreates the shape, including a concurrent write that wins the tie. Tracking whether recreation was intentional is future work.
- Clients would have to advance their logical clocks after receiving remote operations. The starter reads supplied clocks and does not implement clients or transport.
- The limit is 10,000 distinct operations. There is no editor, grouping, undo, storage, compaction or network layer yet.

The larger scope and proposed benchmarks are in [the plan](docs/plan.md).
