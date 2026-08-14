"""Learning & Development Information."""
from __future__ import annotations

from datetime import date
from typing import Literal, Optional

from mcp.server.fastmcp import FastMCP

from hr_mcp.data.models import Enrollment
from hr_mcp.data.store import store


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def list_courses(
        topic: Optional[str] = None,
        level: Optional[Literal["beginner", "intermediate", "advanced"]] = None,
    ) -> list[dict]:
        """List available courses, optionally filtered by topic and/or level."""
        return [c.model_dump() for c in store.search_courses(topic=topic, level=level)]

    @mcp.tool()
    def get_course(course_id: str) -> dict:
        """Return full details for a course."""
        c = store.courses.get(course_id)
        if c is None:
            return {"error": f"Unknown course {course_id}"}
        return c.model_dump()

    @mcp.tool()
    def enroll_in_course(employee_id: str, course_id: str) -> dict:
        """Enroll an employee in a course."""
        if employee_id not in store.employees:
            return {"error": f"Unknown employee {employee_id}"}
        if course_id not in store.courses:
            return {"error": f"Unknown course {course_id}"}
        # dedupe
        for e in store.enrollments.values():
            if e.employee_id == employee_id and e.course_id == course_id and not e.completed:
                return {"error": "Already enrolled", "enrollment": e.model_dump()}
        enr = Enrollment(
            id=store.gen_enrollment.next(),
            employee_id=employee_id,
            course_id=course_id,
            enrolled_on=date(2026, 8, 14),
        )
        store.enrollments[enr.id] = enr
        return enr.model_dump()

    @mcp.tool()
    def get_learning_history(employee_id: str) -> list[dict]:
        """Return all enrollments (completed and active) for an employee."""
        items = [e for e in store.enrollments.values() if e.employee_id == employee_id]
        items.sort(key=lambda e: e.enrolled_on, reverse=True)
        return [e.model_dump() for e in items]

    @mcp.tool()
    def get_recommended_courses(employee_id: str, limit: int = 5) -> list[dict]:
        """Recommend courses based on the employee's role, department, and skills."""
        emp = store.employees.get(employee_id)
        if emp is None:
            return [{"error": f"Unknown employee {employee_id}"}]
        signals = " ".join([emp.role, emp.department] + emp.skills).lower()
        scored = []
        for c in store.courses.values():
            hay = f"{c.title} {c.topic} {' '.join(c.tags)} {c.description}".lower()
            score = sum(1 for w in signals.split() if w and w in hay)
            if score:
                scored.append((score, c))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [c.model_dump() for _, c in scored[:limit]]
