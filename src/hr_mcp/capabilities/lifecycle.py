"""Employee Lifecycle Support (onboarding, offboarding, transfers, profile)."""
from __future__ import annotations

from datetime import date
from typing import Optional

from mcp.server.fastmcp import FastMCP

from hr_mcp.data.models import (
    Employee,
    OffboardingCase,
    OnboardingCase,
    TransferRequest,
)
from hr_mcp.data.store import store


_ONBOARDING_CHECKLIST = [
    {"task": "HR orientation session", "owner": "HR", "done": False},
    {"task": "Laptop and access provisioning", "owner": "IT", "done": False},
    {"task": "Security & compliance training", "owner": "Security", "done": False},
    {"task": "Team introductions", "owner": "Manager", "done": False},
    {"task": "Buddy assigned (90-day)", "owner": "HR", "done": False},
    {"task": "30-60-90 day plan drafted", "owner": "Manager", "done": False},
]

_OFFBOARDING_CHECKLIST = [
    {"task": "Resignation acknowledged", "owner": "HR", "done": False},
    {"task": "Knowledge transfer plan", "owner": "Manager", "done": False},
    {"task": "Return of company assets", "owner": "IT", "done": False},
    {"task": "Access revocation", "owner": "IT", "done": False},
    {"task": "Exit interview", "owner": "HR", "done": False},
    {"task": "Final settlement processing", "owner": "Payroll", "done": False},
]


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def get_employee_profile(employee_id: str) -> dict:
        """Return the profile of an employee."""
        emp = store.employees.get(employee_id)
        if emp is None:
            return {"error": f"Unknown employee {employee_id}"}
        return emp.model_dump()

    @mcp.tool()
    def list_employees(department: Optional[str] = None) -> list[dict]:
        """List employees, optionally filtered by department."""
        items = list(store.employees.values())
        if department:
            items = [e for e in items if e.department.lower() == department.lower()]
        return [e.model_dump() for e in items]

    @mcp.tool()
    def initiate_onboarding(
        name: str,
        email: str,
        department: str,
        role: str,
        start_date: date,
        location: str,
        manager_id: Optional[str] = None,
    ) -> dict:
        """Create a new employee record and open an onboarding case with a standard checklist."""
        new_id = f"E{len(store.employees) + 1:03d}"
        emp = Employee(
            id=new_id, name=name, email=email, department=department, role=role,
            manager_id=manager_id, hire_date=start_date, location=location,
        )
        store.employees[new_id] = emp
        case = OnboardingCase(
            id=store.gen_onboarding.next(),
            employee_id=new_id,
            start_date=start_date,
            status="in_progress",
            checklist=[dict(item) for item in _ONBOARDING_CHECKLIST],
        )
        store.onboarding[case.id] = case
        return {"employee": emp.model_dump(), "onboarding_case": case.model_dump()}

    @mcp.tool()
    def get_onboarding_status(case_id: str) -> dict:
        """Return status and checklist for an onboarding case."""
        case = store.onboarding.get(case_id)
        if case is None:
            return {"error": f"Unknown onboarding case {case_id}"}
        return case.model_dump()

    @mcp.tool()
    def initiate_offboarding(
        employee_id: str, last_working_day: date, reason: str
    ) -> dict:
        """Open an offboarding case for a departing employee."""
        if employee_id not in store.employees:
            return {"error": f"Unknown employee {employee_id}"}
        case = OffboardingCase(
            id=store.gen_offboarding.next(),
            employee_id=employee_id,
            last_working_day=last_working_day,
            reason=reason,
            status="in_progress",
            checklist=[dict(item) for item in _OFFBOARDING_CHECKLIST],
        )
        store.offboarding[case.id] = case
        return case.model_dump()

    @mcp.tool()
    def request_internal_transfer(
        employee_id: str, target_department: str, target_role: Optional[str] = None
    ) -> dict:
        """File an internal transfer request."""
        if employee_id not in store.employees:
            return {"error": f"Unknown employee {employee_id}"}
        req = TransferRequest(
            id=store.gen_transfer.next(),
            employee_id=employee_id,
            target_department=target_department,
            target_role=target_role,
            status="pending",
        )
        store.transfers[req.id] = req
        return req.model_dump()
