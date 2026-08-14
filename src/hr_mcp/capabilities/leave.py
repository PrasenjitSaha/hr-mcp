"""Leave & Attendance Support."""
from __future__ import annotations

from datetime import date
from typing import Literal, Optional

from mcp.server.fastmcp import FastMCP

from hr_mcp.data.models import LeaveRequest
from hr_mcp.data.store import store


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def get_leave_balance(employee_id: str) -> dict:
        """Return remaining leave balances (annual / sick / casual / comp-off) for an employee."""
        bal = store.leave_balances.get(employee_id)
        if bal is None:
            return {"error": f"No leave balance found for {employee_id}"}
        return bal.model_dump()

    @mcp.tool()
    def list_leave_requests(
        employee_id: str,
        status: Optional[Literal["pending", "approved", "rejected", "cancelled"]] = None,
    ) -> list[dict]:
        """List leave requests for an employee, optionally filtered by status."""
        items = [r for r in store.leave_requests.values() if r.employee_id == employee_id]
        if status:
            items = [r for r in items if r.status == status]
        items.sort(key=lambda r: r.start_date, reverse=True)
        return [r.model_dump() for r in items]

    @mcp.tool()
    def apply_leave(
        employee_id: str,
        leave_type: Literal["annual", "sick", "casual", "comp_off", "maternity", "paternity"],
        start_date: date,
        end_date: date,
        reason: str,
    ) -> dict:
        """Submit a new leave request. Returns the created request (status = pending)."""
        if employee_id not in store.employees:
            return {"error": f"Unknown employee {employee_id}"}
        if end_date < start_date:
            return {"error": "end_date must be on or after start_date"}
        req = LeaveRequest(
            id=store.gen_leave.next(),
            employee_id=employee_id,
            leave_type=leave_type,
            start_date=start_date,
            end_date=end_date,
            status="pending",
            reason=reason,
        )
        store.leave_requests[req.id] = req
        return req.model_dump()

    @mcp.tool()
    def cancel_leave(request_id: str) -> dict:
        """Cancel a pending or approved leave request."""
        req = store.leave_requests.get(request_id)
        if req is None:
            return {"error": f"Unknown leave request {request_id}"}
        if req.status in ("cancelled", "rejected"):
            return {"error": f"Request already {req.status}"}
        req = req.model_copy(update={"status": "cancelled"})
        store.leave_requests[request_id] = req
        return req.model_dump()

    @mcp.tool()
    def get_attendance(employee_id: str, from_date: date, to_date: date) -> list[dict]:
        """Return attendance records for an employee within a date range (inclusive)."""
        records = [
            r for r in store.attendance
            if r.employee_id == employee_id and from_date <= r.day <= to_date
        ]
        records.sort(key=lambda r: r.day)
        return [r.model_dump() for r in records]

    @mcp.tool()
    def list_holidays(year: int, region: Optional[str] = None) -> list[dict]:
        """List company holidays for a year, optionally filtered by region (e.g. IN, GLOBAL)."""
        items = [h for h in store.holidays if h.date.year == year]
        if region:
            items = [h for h in items if h.region == region or h.region == "GLOBAL"]
        items.sort(key=lambda h: h.date)
        return [h.model_dump() for h in items]
