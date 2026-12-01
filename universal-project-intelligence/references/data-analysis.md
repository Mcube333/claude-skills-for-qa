# Data and persistence analysis

Identify data stores and the evidence for them (engines, schemas, tables/collections, entities, relationships,
repositories/DAOs, migrations, query layers, transaction boundaries, caches, queues, object storage).

Document, only where evidence supports it:
- data ownership by service/module
- entity relationships and cardinality; keys, constraints, indexes
- schema evolution and migration ordering
- validation, consistency and transaction handling; data lifecycle/retention if documented
- **test data**: fixtures, factories, seeds and cleanup strategy (feeds Phase 2 test-data design)

Rules:
- Draw an ERD only when evidence is sufficient; do not infer the production schema from a partial ORM model.
- Never print real customer data, secrets or sensitive row values.
- Mark anything not confirmed against a running database as INFERRED or UNVERIFIED.
