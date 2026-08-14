"""Pydantic models for HR entities.

These are the only shapes exposed by the MCP server; downstream tools accept
and return these (or plain dicts derived from them via `.model_dump()`).
"""
from __future__ import annotations

from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field

LeaveType = Literal["annual", "sick", "casual", "comp_off", "maternity", "paternity"]
LeaveStatus = Literal["pending", "approved", "rejected", "cancelled"]
ExpenseStatus = Literal["submitted", "under_review", "approved", "reimbursed", "rejected"]
LifecycleStatus = Literal["not_started", "in_progress", "completed", "on_hold"]


class Employee(BaseModel):
    id: str
    name: str
    email: str
    department: str
    role: str
    manager_id: Optional[str] = None
    hire_date: date
    location: str
    skills: list[str] = Field(default_factory=list)


class LeaveBalance(BaseModel):
    employee_id: str
    annual: float
    sick: float
    casual: float
    comp_off: float


class LeaveRequest(BaseModel):
    id: str
    employee_id: str
    leave_type: LeaveType
    start_date: date
    end_date: date
    status: LeaveStatus
    reason: str


class AttendanceRecord(BaseModel):
    employee_id: str
    day: date
    check_in: Optional[str] = None
    check_out: Optional[str] = None
    hours_worked: float = 0.0
    status: Literal["present", "absent", "leave", "holiday", "weekend"] = "present"


class Holiday(BaseModel):
    date: date
    name: str
    region: str = "GLOBAL"


class Compensation(BaseModel):
    employee_id: str
    currency: str
    base_annual: float
    variable_annual: float
    total_ctc: float
    effective_from: date


class Benefit(BaseModel):
    id: str
    name: str
    category: str
    description: str
    provider: str
    coverage: str


class PayslipLine(BaseModel):
    label: str
    amount: float


class Payslip(BaseModel):
    employee_id: str
    month: int
    year: int
    currency: str
    earnings: list[PayslipLine]
    deductions: list[PayslipLine]
    net_pay: float


class TaxDeclaration(BaseModel):
    employee_id: str
    fiscal_year: str
    regime: Literal["old", "new"]
    submitted: bool
    total_declared: float
    currency: str


class OnboardingCase(BaseModel):
    id: str
    employee_id: str
    start_date: date
    status: LifecycleStatus
    checklist: list[dict]


class OffboardingCase(BaseModel):
    id: str
    employee_id: str
    last_working_day: date
    reason: str
    status: LifecycleStatus
    checklist: list[dict]


class TransferRequest(BaseModel):
    id: str
    employee_id: str
    target_department: str
    target_role: Optional[str]
    status: Literal["pending", "approved", "rejected"]


class Course(BaseModel):
    id: str
    title: str
    topic: str
    level: Literal["beginner", "intermediate", "advanced"]
    duration_hours: float
    description: str
    tags: list[str] = Field(default_factory=list)


class Enrollment(BaseModel):
    id: str
    employee_id: str
    course_id: str
    enrolled_on: date
    completed: bool = False
    completed_on: Optional[date] = None
    score: Optional[float] = None


class ReviewCycle(BaseModel):
    id: str
    name: str
    start_date: date
    end_date: date
    active: bool


class Goal(BaseModel):
    id: str
    employee_id: str
    cycle_id: str
    title: str
    description: str
    due_date: date
    weight: float
    status: Literal["draft", "active", "achieved", "missed"] = "draft"


class PerformanceReview(BaseModel):
    employee_id: str
    cycle_id: str
    self_rating: Optional[float] = None
    manager_rating: Optional[float] = None
    self_comments: Optional[str] = None
    manager_comments: Optional[str] = None
    finalized: bool = False


class Expense(BaseModel):
    id: str
    employee_id: str
    category: str
    amount: float
    currency: str
    incurred_on: date
    status: ExpenseStatus
    description: str
    receipt_url: Optional[str] = None


class TravelPolicy(BaseModel):
    travel_class: Literal["domestic", "international"]
    destination_type: Literal["metro", "non_metro", "tier1", "tier2", "any"]
    per_diem: float
    currency: str
    lodging_cap: float
    class_of_travel: str
    notes: str


class Policy(BaseModel):
    id: str
    title: str
    category: str
    body: str
    effective_date: date
    tags: list[str] = Field(default_factory=list)


class FAQ(BaseModel):
    id: str
    question: str
    answer: str
    category: str
    tags: list[str] = Field(default_factory=list)
