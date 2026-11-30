# CONTINUUM Core

A lightweight, dependency-free Python prototype for persistent task scheduling on edge devices.

## Features

- SQLite persistence across restarts
- Expiring task leases and fencing tokens
- Recovery of abandoned tasks
- Parameterized SQL

## Quick start

Requires Python 3.10 or later.

```python
from continuum_core import Queue
q = Queue('tasks.db')
q.enqueue('example')
job = q.claim()
if job:
    ident, payload, token = job
    print(payload)
    q.complete(ident, token)
q.close()
```

Run tests: `python -m unittest discover -v`.

## Limitations

Early-stage prototype. At-least-once delivery; external effects require idempotency. Use a trusted local database and one connection per worker. No authentication or network service is included. Do not store secrets in task payloads.

See [design](docs/design.md) and [contributing](CONTRIBUTING.md). Licensed under MIT.
