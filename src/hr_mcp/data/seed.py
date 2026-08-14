"""Seed the in-memory store with representative HR data."""
from __future__ import annotations

from datetime import date

from hr_mcp.data.models import (
    AttendanceRecord,
    Benefit,
    Compensation,
    Course,
    Employee,
    FAQ,
    Goal,
    Holiday,
    LeaveBalance,
    LeaveRequest,
    Payslip,
    PayslipLine,
    PerformanceReview,
    Policy,
    ReviewCycle,
    TaxDeclaration,
    TravelPolicy,
)


def seed(store) -> None:
    _seed_employees(store)
    _seed_leave(store)
    _seed_attendance(store)
    _seed_holidays(store)
    _seed_compensation(store)
    _seed_benefits(store)
    _seed_payslips(store)
    _seed_tax(store)
    _seed_learning(store)
    _seed_performance(store)
    _seed_travel(store)
    _seed_policies(store)
    _seed_faqs(store)


def _seed_employees(store) -> None:
    employees = [
        Employee(id="E001", name="Prasenjit Saha", email="prasenjit-s@devcoe.onmicrosoft.com",
                 department="Engineering", role="AI Engineer",
                 manager_id="E005", hire_date=date(2021, 3, 15),
                 location="Bengaluru", skills=["python", "aws", "microservices"]),
        Employee(id="E002", name="Priya Nair", email="priya.nair@example.com",
                 department="Engineering", role="Engineering Manager",
                 manager_id="E006", hire_date=date(2019, 7, 1),
                 location="Bengaluru", skills=["leadership", "system-design"]),
        Employee(id="E003", name="Rohan Verma", email="rohan.verma@example.com",
                 department="Product", role="Product Manager",
                 manager_id="E006", hire_date=date(2022, 1, 10),
                 location="Mumbai", skills=["roadmapping", "analytics"]),
        Employee(id="E004", name="Isha Kapoor", email="isha.kapoor@example.com",
                 department="Design", role="UX Designer",
                 manager_id="E006", hire_date=date(2023, 6, 20),
                 location="Pune", skills=["figma", "user-research"]),
        Employee(id="E005", name="Vikram Rao", email="vikram.rao@example.com",
                 department="Engineering", role="Director of Engineering",
                 manager_id="E006", hire_date=date(2017, 4, 5),
                 location="Bengaluru", skills=["architecture", "leadership"]),
        Employee(id="E006", name="Neha Iyer", email="neha.iyer@example.com",
                 department="Executive", role="VP Engineering",
                 manager_id=None, hire_date=date(2015, 2, 1),
                 location="Bengaluru", skills=["strategy", "org-design"]),
        Employee(id="E007", name="Karan Mehta", email="karan.mehta@example.com",
                 department="Sales", role="Account Executive",
                 manager_id="E009", hire_date=date(2022, 9, 12),
                 location="Delhi", skills=["negotiation", "b2b"]),
        Employee(id="E008", name="Sara Ali", email="sara.ali@example.com",
                 department="People", role="HR Business Partner",
                 manager_id="E010", hire_date=date(2020, 11, 3),
                 location="Bengaluru", skills=["employee-relations", "policy"]),
        Employee(id="E009", name="Devansh Shah", email="devansh.shah@example.com",
                 department="Sales", role="Sales Director",
                 manager_id="E006", hire_date=date(2018, 5, 25),
                 location="Mumbai", skills=["sales-strategy"]),
        Employee(id="E010", name="Meera Krishnan", email="meera.krishnan@example.com",
                 department="People", role="Chief People Officer",
                 manager_id="E006", hire_date=date(2016, 8, 10),
                 location="Bengaluru", skills=["people-strategy", "comp-and-ben"]),
    ]
    for e in employees:
        store.employees[e.id] = e


def _seed_leave(store) -> None:
    for e_id in store.employees:
        store.leave_balances[e_id] = LeaveBalance(
            employee_id=e_id, annual=18.0, sick=10.0, casual=6.0, comp_off=2.0
        )
    # a couple of existing requests
    sample = [
        LeaveRequest(id="LR100", employee_id="E001", leave_type="annual",
                     start_date=date(2026, 9, 1), end_date=date(2026, 9, 5),
                     status="approved", reason="Family trip"),
        LeaveRequest(id="LR101", employee_id="E001", leave_type="sick",
                     start_date=date(2026, 7, 15), end_date=date(2026, 7, 16),
                     status="approved", reason="Fever"),
        LeaveRequest(id="LR102", employee_id="E003", leave_type="annual",
                     start_date=date(2026, 10, 10), end_date=date(2026, 10, 14),
                     status="pending", reason="Diwali break"),
    ]
    for r in sample:
        store.leave_requests[r.id] = r


def _seed_attendance(store) -> None:
    # Two weeks of attendance for E001 as an example
    for day_offset in range(14):
        d = date(2026, 8, 1 + day_offset)
        weekday = d.weekday()
        if weekday >= 5:
            status = "weekend"
            ci = co = None
            hours = 0.0
        else:
            status = "present"
            ci, co = "09:15", "18:30"
            hours = 8.5
        store.attendance.append(
            AttendanceRecord(employee_id="E001", day=d, check_in=ci,
                             check_out=co, hours_worked=hours, status=status)
        )


def _seed_holidays(store) -> None:
    store.holidays.extend([
        Holiday(date=date(2026, 1, 26), name="Republic Day", region="IN"),
        Holiday(date=date(2026, 3, 25), name="Holi", region="IN"),
        Holiday(date=date(2026, 8, 15), name="Independence Day", region="IN"),
        Holiday(date=date(2026, 10, 2), name="Gandhi Jayanti", region="IN"),
        Holiday(date=date(2026, 10, 20), name="Diwali", region="IN"),
        Holiday(date=date(2026, 12, 25), name="Christmas", region="GLOBAL"),
        Holiday(date=date(2026, 1, 1), name="New Year's Day", region="GLOBAL"),
    ])


def _seed_compensation(store) -> None:
    values = {
        "E001": (2_400_000, 300_000),
        "E002": (4_200_000, 800_000),
        "E003": (2_800_000, 400_000),
        "E004": (1_800_000, 200_000),
        "E005": (6_000_000, 1_500_000),
        "E006": (9_500_000, 3_000_000),
        "E007": (1_500_000, 900_000),  # sales — larger variable
        "E008": (2_200_000, 200_000),
        "E009": (4_500_000, 2_500_000),
        "E010": (8_500_000, 2_000_000),
    }
    for eid, (base, var) in values.items():
        store.compensation[eid] = Compensation(
            employee_id=eid, currency="INR",
            base_annual=float(base), variable_annual=float(var),
            total_ctc=float(base + var), effective_from=date(2026, 4, 1),
        )


def _seed_benefits(store) -> None:
    benefits = [
        Benefit(id="B01", name="Group Health Insurance",
                category="Health", description="Family floater cover of 10 lakh INR",
                provider="ICICI Lombard", coverage="Employee + spouse + 2 kids + parents"),
        Benefit(id="B02", name="Term Life Insurance",
                category="Health", description="3x annual base life cover",
                provider="HDFC Life", coverage="Employee"),
        Benefit(id="B03", name="Meal Card",
                category="Wellness", description="Monthly tax-free meal allowance",
                provider="Sodexo", coverage="Employee"),
        Benefit(id="B04", name="Wellness Reimbursement",
                category="Wellness", description="Up to 25,000 INR / year for gym, therapy, fitness",
                provider="Internal", coverage="Employee"),
        Benefit(id="B05", name="Learning Budget",
                category="Growth", description="Up to 50,000 INR / year for courses and conferences",
                provider="Internal", coverage="Employee"),
        Benefit(id="B06", name="Home-office Allowance",
                category="Work", description="One-time 40,000 INR for setup",
                provider="Internal", coverage="Employee"),
    ]
    for b in benefits:
        store.benefits[b.id] = b
    # everyone gets B01..B06
    for eid in store.employees:
        store.employee_benefits[eid] = [b.id for b in benefits]


def _seed_payslips(store) -> None:
    # A single recent payslip for each employee (March 2026)
    for eid, comp in store.compensation.items():
        monthly_base = comp.base_annual / 12
        earnings = [
            PayslipLine(label="Basic", amount=round(monthly_base * 0.4, 2)),
            PayslipLine(label="HRA", amount=round(monthly_base * 0.2, 2)),
            PayslipLine(label="Special Allowance", amount=round(monthly_base * 0.35, 2)),
            PayslipLine(label="LTA", amount=round(monthly_base * 0.05, 2)),
        ]
        deductions = [
            PayslipLine(label="Provident Fund", amount=round(monthly_base * 0.12, 2)),
            PayslipLine(label="Professional Tax", amount=200.0),
            PayslipLine(label="TDS", amount=round(monthly_base * 0.15, 2)),
        ]
        gross = sum(x.amount for x in earnings)
        total_ded = sum(x.amount for x in deductions)
        store.payslips[(eid, 3, 2026)] = Payslip(
            employee_id=eid, month=3, year=2026, currency=comp.currency,
            earnings=earnings, deductions=deductions,
            net_pay=round(gross - total_ded, 2),
        )


def _seed_tax(store) -> None:
    for eid in store.employees:
        store.tax_declarations[(eid, "FY25-26")] = TaxDeclaration(
            employee_id=eid, fiscal_year="FY25-26", regime="new",
            submitted=True, total_declared=150000.0, currency="INR",
        )


def _seed_learning(store) -> None:
    courses = [
        Course(id="C01", title="Python for Backend Engineering",
               topic="python", level="intermediate", duration_hours=12,
               description="Async, typing, packaging, testing.",
               tags=["python", "backend", "engineering"]),
        Course(id="C02", title="AWS Solutions Architect Prep",
               topic="cloud", level="advanced", duration_hours=24,
               description="Study path for the SAA-C03 certification.",
               tags=["aws", "cloud", "certification"]),
        Course(id="C03", title="Design Thinking Fundamentals",
               topic="design", level="beginner", duration_hours=6,
               description="Human-centered design basics.",
               tags=["design", "ux"]),
        Course(id="C04", title="Leading Distributed Teams",
               topic="leadership", level="intermediate", duration_hours=8,
               description="Practical playbook for managers of remote teams.",
               tags=["leadership", "management"]),
        Course(id="C05", title="Financial Planning for Salaried Employees",
               topic="finance", level="beginner", duration_hours=4,
               description="Tax regimes, investments, retirement planning.",
               tags=["finance", "personal"]),
        Course(id="C06", title="Effective Business Communication",
               topic="communication", level="beginner", duration_hours=5,
               description="Writing, presenting, negotiating at work.",
               tags=["communication", "soft-skills"]),
        Course(id="C07", title="Product Analytics with SQL",
               topic="analytics", level="intermediate", duration_hours=10,
               description="Cohorts, funnels, retention with SQL.",
               tags=["analytics", "sql", "product"]),
        Course(id="C08", title="Security Awareness for Employees",
               topic="security", level="beginner", duration_hours=2,
               description="Phishing, passwords, data handling.",
               tags=["security", "compliance"]),
    ]
    for c in courses:
        store.courses[c.id] = c


def _seed_performance(store) -> None:
    cycle = ReviewCycle(
        id="CY2026H1", name="H1 2026 Performance Cycle",
        start_date=date(2026, 1, 1), end_date=date(2026, 6, 30), active=True,
    )
    store.review_cycles[cycle.id] = cycle
    # a couple of goals + one in-progress review
    goals = [
        Goal(id="GL100", employee_id="E001", cycle_id=cycle.id,
             title="Migrate payments service to async",
             description="Replace sync callers, add end-to-end tests.",
             due_date=date(2026, 6, 15), weight=0.5, status="active"),
        Goal(id="GL101", employee_id="E001", cycle_id=cycle.id,
             title="Mentor two junior engineers",
             description="Weekly 1:1, code review, growth plans.",
             due_date=date(2026, 6, 30), weight=0.3, status="active"),
    ]
    for g in goals:
        store.goals[g.id] = g

    store.reviews[("E001", cycle.id)] = PerformanceReview(
        employee_id="E001", cycle_id=cycle.id,
        self_rating=4.0, manager_rating=None,
        self_comments="Delivered async migration on time. Mentored 2 juniors.",
        manager_comments=None, finalized=False,
    )


def _seed_travel(store) -> None:
    store.travel_policies.extend([
        TravelPolicy(travel_class="domestic", destination_type="metro",
                     per_diem=2500.0, currency="INR", lodging_cap=8000.0,
                     class_of_travel="Economy air / AC-2 rail",
                     notes="Preferred vendors: MakeMyTrip, Yatra. Book 7+ days ahead."),
        TravelPolicy(travel_class="domestic", destination_type="non_metro",
                     per_diem=1800.0, currency="INR", lodging_cap=5000.0,
                     class_of_travel="Economy air / AC-2 rail",
                     notes="Prefer rail for < 500 km trips."),
        TravelPolicy(travel_class="international", destination_type="tier1",
                     per_diem=75.0, currency="USD", lodging_cap=250.0,
                     class_of_travel="Economy up to 8h; Premium Economy 8h+",
                     notes="Business class only with VP+ approval."),
        TravelPolicy(travel_class="international", destination_type="tier2",
                     per_diem=50.0, currency="USD", lodging_cap=180.0,
                     class_of_travel="Economy",
                     notes="Group corporate rate hotels only."),
    ])


def _seed_policies(store) -> None:
    policies = [
        Policy(id="P01", title="Annual Leave Policy", category="Leave",
               effective_date=date(2026, 1, 1),
               tags=["leave", "annual", "vacation", "pto"],
               body=(
                   "All full-time employees are entitled to 18 days of annual leave per calendar year, "
                   "credited on 1 January. Up to 10 unused days may be carried forward. Leave must be "
                   "applied for at least 3 working days in advance except in emergencies. Managerial "
                   "approval is required. Sandwich leaves (Fri+Mon) count as 4 days if the intervening "
                   "weekend is included in the request."
               )),
        Policy(id="P02", title="Sick Leave Policy", category="Leave",
               effective_date=date(2026, 1, 1),
               tags=["leave", "sick", "medical"],
               body=(
                   "Employees receive 10 days of sick leave annually. Medical certificate is mandatory "
                   "for absences longer than 2 consecutive working days. Unused sick leave does not "
                   "carry forward and is not encashable."
               )),
        Policy(id="P03", title="Maternity & Paternity Leave", category="Leave",
               effective_date=date(2026, 1, 1),
               tags=["leave", "maternity", "paternity", "parental"],
               body=(
                   "Maternity leave is 26 weeks paid. Paternity leave is 4 weeks paid, to be availed "
                   "within 6 months of childbirth. Adoption of a child under 3 years qualifies the "
                   "primary caregiver for 12 weeks of paid leave."
               )),
        Policy(id="P04", title="Work-from-Home Policy", category="Work Arrangement",
               effective_date=date(2026, 4, 1),
               tags=["remote", "wfh", "hybrid"],
               body=(
                   "Employees may work from home up to 2 days per week by default. Fully remote work "
                   "requires a documented agreement with the manager and HR. Presence in office is "
                   "expected for all-hands, quarterly reviews, and offsites."
               )),
        Policy(id="P05", title="Travel Reimbursement Policy", category="Travel & Expense",
               effective_date=date(2026, 4, 1),
               tags=["travel", "expense", "reimbursement", "per-diem"],
               body=(
                   "All business travel must be pre-approved by the reporting manager and cost centre "
                   "owner. Bookings should be made through the corporate travel portal. Per-diem, "
                   "class of travel, and lodging caps vary by destination — refer to the travel matrix. "
                   "Receipts are required for reimbursements above 500 INR."
               )),
        Policy(id="P06", title="Code of Conduct", category="Ethics",
               effective_date=date(2025, 1, 1),
               tags=["conduct", "ethics", "compliance"],
               body=(
                   "Employees are expected to act with integrity, treat colleagues with respect, and "
                   "avoid conflicts of interest. Harassment, discrimination, retaliation, and misuse of "
                   "company resources are grounds for disciplinary action up to and including termination."
               )),
        Policy(id="P07", title="Anti-Harassment (POSH) Policy", category="Ethics",
               effective_date=date(2025, 1, 1),
               tags=["posh", "harassment", "compliance", "ethics"],
               body=(
                   "The company follows the Sexual Harassment of Women at Workplace (Prevention, "
                   "Prohibition and Redressal) Act, 2013. Complaints can be raised via the Internal "
                   "Committee (posh@company.example) and will be investigated confidentially within 90 days."
               )),
        Policy(id="P08", title="Performance Management Policy", category="Performance",
               effective_date=date(2026, 1, 1),
               tags=["performance", "review", "goals", "appraisal"],
               body=(
                   "Performance is reviewed semi-annually (H1 and H2 cycles). Goals are set at the start "
                   "of each cycle by the employee in collaboration with the manager. Ratings use a 1-5 "
                   "scale. Compensation revisions are effective 1 April, based on the H2 cycle from the "
                   "previous calendar year."
               )),
        Policy(id="P09", title="Learning & Development Policy", category="Learning",
               effective_date=date(2026, 4, 1),
               tags=["learning", "development", "training", "certification"],
               body=(
                   "Each employee has an annual learning budget of 50,000 INR. Certifications directly "
                   "relevant to the role may be fully reimbursed on completion. External conferences "
                   "require director-level approval."
               )),
        Policy(id="P10", title="Onboarding Policy", category="Lifecycle",
               effective_date=date(2026, 1, 1),
               tags=["onboarding", "lifecycle", "new-hire"],
               body=(
                   "New hires complete a 30-day onboarding programme covering HR orientation, tooling "
                   "setup, security training, and team integration. A buddy is assigned for the first 90 days."
               )),
        Policy(id="P11", title="Exit & Offboarding Policy", category="Lifecycle",
               effective_date=date(2026, 1, 1),
               tags=["offboarding", "lifecycle", "exit", "resignation", "notice"],
               body=(
                   "Notice period is 60 days for employees, 30 days for interns. During notice, "
                   "employees complete knowledge transfer, return company assets, and participate in an "
                   "exit interview. Final settlement is processed within 45 days of the last working day."
               )),
        Policy(id="P12", title="Data Privacy Policy", category="Compliance",
               effective_date=date(2026, 1, 1),
               tags=["privacy", "gdpr", "dpdp", "compliance"],
               body=(
                   "The company processes employee personal data only for legitimate HR purposes. "
                   "Employees may request access, correction, or deletion of their data via privacy@company.example."
               )),
    ]
    for p in policies:
        store.policies[p.id] = p


def _seed_faqs(store) -> None:
    faqs = [
        FAQ(id="F01", category="Leave",
            question="How many annual leave days do I get?",
            answer="Full-time employees get 18 days of annual leave per calendar year, credited on 1 January.",
            tags=["leave", "annual"]),
        FAQ(id="F02", category="Leave",
            question="Can I carry forward unused annual leave?",
            answer="Yes — up to 10 unused days can be carried forward to the next year.",
            tags=["leave", "carry-forward"]),
        FAQ(id="F03", category="Leave",
            question="What is the paternity leave duration?",
            answer="4 weeks of paid paternity leave, to be availed within 6 months of childbirth.",
            tags=["leave", "paternity"]),
        FAQ(id="F04", category="Payroll",
            question="When is salary credited?",
            answer="Salary is credited on the last working day of each month.",
            tags=["payroll", "salary"]),
        FAQ(id="F05", category="Payroll",
            question="How do I download my payslip?",
            answer="Payslips are available in the HR portal under My Payroll → Payslips.",
            tags=["payroll", "payslip"]),
        FAQ(id="F06", category="Benefits",
            question="Are my parents covered under the health insurance?",
            answer="Yes — the group health insurance covers employee, spouse, up to 2 children, and both parents.",
            tags=["benefits", "insurance", "parents"]),
        FAQ(id="F07", category="Travel",
            question="What is the domestic metro per-diem?",
            answer="INR 2,500/day for domestic metro cities. Refer to Travel Reimbursement Policy for full matrix.",
            tags=["travel", "per-diem"]),
        FAQ(id="F08", category="Learning",
            question="How much learning budget do I have?",
            answer="Every employee gets an annual learning budget of INR 50,000 for courses and conferences.",
            tags=["learning", "budget"]),
        FAQ(id="F09", category="Performance",
            question="When do performance reviews happen?",
            answer="Performance reviews happen semi-annually in H1 (Jan–Jun) and H2 (Jul–Dec).",
            tags=["performance", "review"]),
        FAQ(id="F10", category="Lifecycle",
            question="What is the notice period for resignation?",
            answer="60 days for full-time employees; 30 days for interns.",
            tags=["notice", "resignation", "offboarding"]),
        FAQ(id="F11", category="Work Arrangement",
            question="Can I work from home?",
            answer="Yes — up to 2 days per week by default. Fully remote arrangements require manager and HR approval.",
            tags=["wfh", "remote", "hybrid"]),
        FAQ(id="F12", category="Compliance",
            question="How do I report a harassment complaint?",
            answer="Email posh@company.example. The Internal Committee investigates confidentially within 90 days.",
            tags=["posh", "harassment", "complaint"]),
    ]
    for f in faqs:
        store.faqs[f.id] = f
