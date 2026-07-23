#!/usr/bin/env sh
set -e

echo "⏳ Waiting for PostgreSQL..."
python - <<'PY'
import os, sys, time
import psycopg

url = os.environ.get("DATABASE_URL", "")
conninfo = url.replace("postgresql+psycopg://", "postgresql://").replace(
    "postgres://", "postgresql://"
)
for attempt in range(1, 31):
    try:
        psycopg.connect(conninfo, connect_timeout=3).close()
        print("✅ Database is ready.")
        sys.exit(0)
    except Exception as exc:  # noqa
        print(f"  ...not ready ({attempt}/30): {exc}")
        time.sleep(2)
sys.exit("❌ Database never became ready")
PY

echo "🚀 Starting uvicorn..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
