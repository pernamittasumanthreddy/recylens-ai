"""CSV exporter for RecycLens AI audit logs."""

from __future__ import annotations

import csv
import io
from typing import Iterable


def export_audit_logs_csv(logs: Iterable) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Timestamp (UTC)", "User", "Action", "Resource Type", "Resource ID", "Description", "IP"])
    for log in logs:
        writer.writerow(
            [
                log.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                log.user.email if log.user else "system",
                log.action,
                log.resource_type,
                log.resource_id,
                log.description,
                log.ip_address or "",
            ]
        )
    return buf.getvalue().encode("utf-8-sig")
