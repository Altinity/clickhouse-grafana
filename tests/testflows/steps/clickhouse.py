import os
import urllib.request
from collections.abc import Callable
from typing import cast

from testflows.core import TestStep

# 127.0.0.1: the published port is IPv4-only, macOS resolves localhost to ::1 first.
CLICKHOUSE_HTTP = os.environ.get("CLICKHOUSE_HTTP", "http://127.0.0.1:8123/")

# CLICKHOUSE_HTTP is operator-controlled, and urllib.request.urlopen would happily open
if not CLICKHOUSE_HTTP.startswith(("http://", "https://")):
    raise ValueError(f"CLICKHOUSE_HTTP must be an http(s) URL, got {CLICKHOUSE_HTTP!r}")


def _clickhouse_query(self, sql: str) -> str:
    """Run a query against the ClickHouse HTTP interface and return its output."""
    request = urllib.request.Request(CLICKHOUSE_HTTP, data=sql.encode("utf-8"))
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8").strip()


# testflows ships no py.typed or stubs, and TestStep.__call__ is an unannotated
clickhouse_query = cast("Callable[..., str]", TestStep(_clickhouse_query))
