"""Benefits & Compensation Guidance."""
from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from hr_mcp.data.store import store


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def get_compensation_summary(employee_id: str) -> dict:
        """Return CTC breakdown (base, variable, total) for an employee."""
        comp = store.compensation.get(employee_id)
        if comp is None:
            return {"error": f"No compensation record for {employee_id}"}
        return comp.model_dump()

    @mcp.tool()
    def list_benefits(employee_id: str) -> list[dict]:
        """List benefits the employee is enrolled in (insurance, meal card, wellness, etc.)."""
        if employee_id not in store.employees:
            return [{"error": f"Unknown employee {employee_id}"}]
        benefit_ids = store.employee_benefits.get(employee_id, [])
        return [store.benefits[b].model_dump() for b in benefit_ids if b in store.benefits]

    @mcp.tool()
    def get_payslip(employee_id: str, month: int, year: int) -> dict:
        """Return the payslip for a given month and year."""
        key = (employee_id, month, year)
        p = store.payslips.get(key)
        if p is None:
            return {
                "error": f"No payslip found for {employee_id} {month}/{year}",
                "available": [
                    {"month": m, "year": y}
                    for (eid, m, y) in store.payslips
                    if eid == employee_id
                ],
            }
        return p.model_dump()

    @mcp.tool()
    def get_tax_declaration_status(employee_id: str, fiscal_year: str) -> dict:
        """Return investment / tax declaration status for a fiscal year (e.g. 'FY25-26')."""
        rec = store.tax_declarations.get((employee_id, fiscal_year))
        if rec is None:
            return {"error": f"No declaration for {employee_id} in {fiscal_year}"}
        return rec.model_dump()
