"""CLI script to purge expired 30-day caller_state, call_metrics, and jwt_nonces rows."""

from __future__ import annotations

import asyncio

from trunk09.config import get_settings
from trunk09.db import PostgresStore


async def main() -> None:
    cfg = get_settings()
    if cfg.database_url is None or not cfg.database_url.get_secret_value().strip():
        print("DATABASE_URL unset; nothing to purge.")
        return
    store = PostgresStore(cfg.database_url.get_secret_value(), retention_days=cfg.retention_days)
    connected = await store.connect(run_migrations=False)
    if not connected:
        print("Could not connect to Postgres; purge skipped.")
        return
    try:
        removed = await store.purge_expired()
        print(f"Purged {removed} expired rows.")
    finally:
        await store.close()


if __name__ == "__main__":
    asyncio.run(main())

