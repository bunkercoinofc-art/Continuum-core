# Design

CONTINUUM Core is a local SQLite-backed queue with expiring leases and fencing tokens. Workers claim tasks and complete them using the current token. Expired tasks can be reclaimed. Delivery is at least once, not exactly once: external effects must be idempotent. Use one Queue instance per worker. The database must reside on a trusted local filesystem. Wall-clock changes can affect leases. This prototype has no authentication, network service, resource monitor or production deployment guarantees.
