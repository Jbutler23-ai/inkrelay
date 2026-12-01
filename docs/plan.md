# Plan

Build the document engine beneath an offline vector editor for designers who need to work separately and merge later. The hard part is preserving both convergence and clear edit semantics through grouping, reordering, deletion, transforms, undo and history compaction.

## Document semantics

- Define stable shape and layer identities, membership, order, parent relationships and properties. Concurrent reparenting must not create cycles.
- Specify what happens when peers move and delete the same shape, undo another edit, or transform a group while a peer edits a child.
- Preserve local undo meaning after remote edits arrive. Convergence alone is insufficient if an edit silently acts on the wrong object.
- Version the operation format and reject incompatible histories before applying partial results.

## Storage and replay

- Persist operations and snapshots locally, with a recovery boundary for interrupted writes.
- Track causal knowledge before discarding deletion or undo history. A returning peer with old operations must not revive discarded state.
- Replay through a simple reference model independently of the optimized incremental implementation.
- Exercise peer exchange in one local harness without accounts, a cloud service or outside network access. The eventual interface uses bundled browser files and a local Python service.

## Proposed qualification

These are unmeasured goals. Use a recorded machine profile with four logical CPU cores and 16 GiB installed RAM. Limit the engine, workers and viewer together to 2 GiB. This is a benchmark profile, not a promise about a hosted desktop.

- Generate 100,000 shapes and one million operations from 32 fictional peers, with fixed seeds and a saved operation schema. Exercise independent replicas sequentially when comparing complete histories, rather than keeping 32 full states in memory.
- Target p95 of 50 ms for applying and materializing one local edit in a loaded document, over 1,000 fixed shape, group and layer edits. Include invalidation and document updates. Measure browser paint separately.
- Target p95 of one second to merge a batch of 10,000 previously unseen operations across 100 fixed batches, including validation and materialization. Keep snapshot load and disk sync as separately reported timings.
- Deliver operations in different orders with duplicates, partitions and delayed peers. Equal accepted operation sets must yield byte identical canonical document snapshots.
- Compare small histories with an independent exhaustive ordering model. Test deletion, group cycles, undo and stale peer recovery explicitly, including crashes during snapshot publication.
- Measure log growth and compaction separately. If the full history cannot fit, process it from disk within the same memory budget.

The current rectangle register is a reference seed. The richer document types, causal protocol, storage, editor and scale harness remain to be built.

## Background

[Preguica, Baquero and Shapiro on replicated data types](https://arxiv.org/abs/1805.06358) explains convergence and concurrency semantics. The repository contains no implementation or sample data from that paper.
