"""In-memory store backing every capability.

Kept intentionally simple: dicts keyed by entity id, plus a few search helpers.
Swap this module for a real HRIS client without touching capability code.
"""
from __future__ import annotations

import itertools
import re
from typing import Iterable

from hr_mcp.data.models import (
    AttendanceRecord,
    Benefit,
    Compensation,
    Course,
    Employee,
    Enrollment,
    Expense,
    FAQ,
    Goal,
    Holiday,
    LeaveBalance,
    LeaveRequest,
    OffboardingCase,
    OnboardingCase,
    Payslip,
    PerformanceReview,
    Policy,
    ReviewCycle,
    TaxDeclaration,
    TransferRequest,
    TravelPolicy,
)


class _IdGen:
    def __init__(self, prefix: str, start: int = 1000) -> None:
        self._prefix = prefix
        self._counter = itertools.count(start)

    def next(self) -> str:
        return f"{self._prefix}{next(self._counter)}"


class Store:
    """Facade over dict-backed collections. One instance per process."""

    def __init__(self) -> None:
        self.employees: dict[str, Employee] = {}
        self.leave_balances: dict[str, LeaveBalance] = {}
        self.leave_requests: dict[str, LeaveRequest] = {}
        self.attendance: list[AttendanceRecord] = []
        self.holidays: list[Holiday] = []
        self.compensation: dict[str, Compensation] = {}
        self.benefits: dict[str, Benefit] = {}
        self.employee_benefits: dict[str, list[str]] = {}  # employee_id -> [benefit_id]
        self.payslips: dict[tuple[str, int, int], Payslip] = {}
        self.tax_declarations: dict[tuple[str, str], TaxDeclaration] = {}
        self.onboarding: dict[str, OnboardingCase] = {}
        self.offboarding: dict[str, OffboardingCase] = {}
        self.transfers: dict[str, TransferRequest] = {}
        self.courses: dict[str, Course] = {}
        self.enrollments: dict[str, Enrollment] = {}
        self.review_cycles: dict[str, ReviewCycle] = {}
        self.goals: dict[str, Goal] = {}
        self.reviews: dict[tuple[str, str], PerformanceReview] = {}
        self.expenses: dict[str, Expense] = {}
        self.travel_policies: list[TravelPolicy] = []
        self.policies: dict[str, Policy] = {}
        self.faqs: dict[str, FAQ] = {}

        # id generators
        self.gen_leave = _IdGen("LR")
        self.gen_expense = _IdGen("EX")
        self.gen_goal = _IdGen("GL")
        self.gen_enrollment = _IdGen("EN")
        self.gen_onboarding = _IdGen("ON")
        self.gen_offboarding = _IdGen("OF")
        self.gen_transfer = _IdGen("TR")

    # ---- search helpers ---------------------------------------------------

    @staticmethod
    def _score(text: str, query: str) -> float:
        """Very small BM25-ish scorer: term overlap normalized by length."""
        if not query.strip():
            return 0.0
        tokens = _tokenize(text)
        q_tokens = _tokenize(query)
        if not tokens or not q_tokens:
            return 0.0
        counts = {t: tokens.count(t) for t in set(q_tokens)}
        raw = sum(counts.values())
        return raw / (len(tokens) ** 0.5)

    def search_policies(self, query: str, top_k: int = 5) -> list[tuple[Policy, float]]:
        scored = [
            (p, self._score(f"{p.title} {p.body} {' '.join(p.tags)} {p.category}", query))
            for p in self.policies.values()
        ]
        scored = [x for x in scored if x[1] > 0]
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def search_faqs(self, query: str, top_k: int = 5) -> list[tuple[FAQ, float]]:
        scored = [
            (f, self._score(f"{f.question} {f.answer} {' '.join(f.tags)} {f.category}", query))
            for f in self.faqs.values()
        ]
        scored = [x for x in scored if x[1] > 0]
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def search_courses(
        self, topic: str | None = None, level: str | None = None
    ) -> list[Course]:
        results: Iterable[Course] = self.courses.values()
        if topic:
            t = topic.lower()
            results = [
                c
                for c in results
                if t in c.topic.lower()
                or t in c.title.lower()
                or any(t in tag.lower() for tag in c.tags)
            ]
        if level:
            results = [c for c in results if c.level == level]
        return list(results)


_WORD = re.compile(r"[A-Za-z0-9_]+")


def _tokenize(text: str) -> list[str]:
    return [w.lower() for w in _WORD.findall(text)]


# module-level singleton, seeded on import
store = Store()

from hr_mcp.data.seed import seed  # noqa: E402  (deliberate circular-safe late import)

seed(store)
