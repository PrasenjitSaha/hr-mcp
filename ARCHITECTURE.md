# HR System MCP - Architecture & Solution Document

**Version:** 1.0  
**Project:** HR System MCP Server  
**Last Updated:** 2026-08-14

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [System Architecture](#system-architecture)
3. [Component Overview](#component-overview)
4. [Data Layer Architecture](#data-layer-architecture)
5. [Capability Modules](#capability-modules)
6. [Transport & Networking](#transport--networking)
7. [Configuration & Environment](#configuration--environment)
8. [Deployment Architecture](#deployment-architecture)
9. [Development Workflow](#development-workflow)
10. [Integration Points](#integration-points)
11. [Security Architecture](#security-architecture)
12. [Scalability & Future Considerations](#scalability--future-considerations)

---

## Executive Summary

The **HR System MCP** is a Model Context Protocol (MCP) server that exposes a comprehensive mock HR system to LLM clients (Claude Desktop, Claude Code, custom agents). The system is built on the FastMCP framework and provides ~30 tools organized across 8 capability groups.

### Key Characteristics

- **Architecture Pattern:** Microservice-like capability modules with shared data layer
- **Protocol:** Model Context Protocol (MCP) over Streamable HTTP
- **Data Model:** In-memory, dictionary-backed store with seed data
- **Scalability:** Single-process, can scale horizontally with Redis/persistent storage
- **Security:** Bearer token authentication + DNS rebinding protection
- **Deployment:** PaaS-ready (Render, Fly.io, Cloud Run) with native health checks

---

## System Architecture

### High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         LLM Clients                              │
│  (Claude Desktop, Claude Code, Custom Agents)                   │
└────────────────────────┬────────────────────────────────────────┘
                         │
              HTTP/Streamable HTTP (MCP)
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                    ASGI Application                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Middleware Stack                                        │  │
│  │  • BearerAuthMiddleware (Auth)                          │  │
│  │  • TransportSecurityMiddleware (DNS Rebinding)         │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                     FastMCP Router                               │
│  Endpoint: /mcp (Streamable HTTP transport)                     │
│  Endpoint: /healthz (Health probe)                              │
└────────────────────────┬────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│              Capability Module Registry                          │
│  ┌────────┬───────────┬──────────┬──────────┬────────────────┐ │
│  │ Leave  │ Benefits  │Lifecycle │ Learning │ Performance    │ │
│  ├────────┼───────────┼──────────┼──────────┼────────────────┤ │
│  │ Travel │ Policy    │ FAQ      │ Resources│ Prompts        │ │
│  └────────┴───────────┴──────────┴──────────┴────────────────┘ │
└────────────────────────┬────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                  Shared Data Layer                               │
│  ┌────────────────────────────────────────────────────────┐    │
│  │         In-Memory Store (Singleton Pattern)            │    │
│  │  • Employees, Leave Balances, Attendance              │    │
│  │  • Compensation, Benefits, Payslips                   │    │
│  │  • Onboarding/Offboarding Cases                       │    │
│  │  • Courses, Enrollments, Reviews                      │    │
│  │  • Expenses, Travel Policies                          │    │
│  │  • Policies, FAQs                                     │    │
│  └────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

### Key Architectural Patterns

| Pattern | Implementation | Purpose |
|---------|----------------|---------|
| **Singleton** | Global `store` instance | Single source of truth for all data |
| **Modular Plugin** | `capabilities/` modules with `register()` | Loose coupling, easy capability addition |
| **Facade** | `Store` class | Abstract underlying dict structures |
| **Middleware Chain** | Starlette routing + custom middleware | Cross-cutting concerns (auth, security) |
| **Strategy** | Transport security configuration | Flexible deployment scenarios |

---

## Component Overview

### Directory Structure

```
hr_mcp/
├── __init__.py                 # Package initialization
├── __main__.py                 # CLI entrypoint (uvicorn runner)
├── server.py                   # FastMCP assembly & registration
├── config.py                   # Environment-based configuration
├── auth.py                     # Bearer token authentication
├── capabilities/               # Feature modules (8 groups)
│   ├── __init__.py
│   ├── leave.py               # Leave & Attendance
│   ├── benefits.py            # Benefits & Compensation
│   ├── lifecycle.py           # Employee Lifecycle
│   ├── learning.py            # Learning & Development
│   ├── performance.py         # Performance Management
│   ├── travel.py              # Travel & Expense
│   ├── policy.py              # HR Policy Search
│   ├── faq.py                 # FAQ Catalog
│   ├── resources.py           # Resource links
│   └── prompts.py             # System prompts
└── data/                       # Data layer
    ├── __init__.py
    ├── models.py              # Pydantic data models
    ├── store.py               # In-memory store
    └── seed.py                # Seed data initialization
```

### Core Dependencies

```
mcp[cli]>=1.2,<2.0              # Model Context Protocol framework
pydantic>=2.6                   # Data validation & serialization
uvicorn>=0.29                   # ASGI server
starlette                       # (via mcp) Web framework
```

---

## Data Layer Architecture

### Store Singleton Pattern

```python
# src/hr_mcp/data/store.py
class Store:
    """Facade over dict-backed collections. One instance per process."""
    
    # Collections (all dict or list based)
    employees: dict[str, Employee]
    leave_balances: dict[str, LeaveBalance]
    leave_requests: dict[str, LeaveRequest]
    attendance: list[AttendanceRecord]
    # ... 20+ more collections
    
    # ID Generators (for creating unique IDs)
    gen_leave: _IdGen
    gen_expense: _IdGen
    # ... more generators
```

**Characteristics:**
- **Singleton:** One global instance created at startup
- **Mutable:** In-memory mutations don't persist across restarts
- **Dict-based:** O(1) lookups by primary key (employee_id, request_id, etc.)
- **Extensible:** Collections easily added without touching capability code

### Data Models

**File:** `src/hr_mcp/data/models.py`

Models implement Pydantic v2 for validation and JSON serialization:

```python
@dataclass
class Employee(BaseModel):
    id: str
    name: str
    email: str
    department: str
    role: str
    # ... more fields

@dataclass
class LeaveBalance(BaseModel):
    employee_id: str
    annual_balance: int
    sick_balance: int
    casual_balance: int
    comp_off_balance: int

@dataclass
class LeaveRequest(BaseModel):
    id: str
    employee_id: str
    leave_type: Literal["annual", "sick", "casual", "comp_off", "maternity", "paternity"]
    start_date: date
    end_date: date
    status: Literal["pending", "approved", "rejected", "cancelled"]
    reason: str
```

**Model Categories:**

| Category | Models |
|----------|--------|
| **Org & Identity** | `Employee`, `Department`, `Role` |
| **Leave** | `LeaveBalance`, `LeaveRequest`, `AttendanceRecord`, `Holiday` |
| **Compensation** | `Compensation`, `Benefit`, `Payslip`, `TaxDeclaration` |
| **Lifecycle** | `OnboardingCase`, `OffboardingCase`, `TransferRequest` |
| **Learning** | `Course`, `Enrollment`, `Goal` |
| **Performance** | `ReviewCycle`, `PerformanceReview` |
| **Travel** | `TravelPolicy`, `Expense` |
| **Policies** | `Policy`, `FAQ` |

### Seed Data

**File:** `src/hr_mcp/data/seed.py`

Initializes the store with mock data at startup:
- **10 sample employees** (E001 through E010)
- **Leave balances, requests, and attendance records**
- **Compensation and benefits catalog**
- **Course and learning enrollments**
- **Travel policies and expenses**
- **HR policies and FAQ entries**

Seeding happens once per process startup, resetting state on restart.

---

## Capability Modules

### Module Registration Pattern

Each capability module follows this structure:

```python
# capabilities/leave.py
from mcp.server.fastmcp import FastMCP
from hr_mcp.data.store import store

def register(mcp: FastMCP) -> None:
    """Register all Leave & Attendance tools with the MCP server."""
    
    @mcp.tool()
    def get_leave_balance(employee_id: str) -> dict:
        """Return remaining leave balances..."""
        bal = store.leave_balances.get(employee_id)
        return bal.model_dump() if bal else {"error": f"..."}
    
    @mcp.tool()
    def list_leave_requests(...) -> list[dict]:
        """List leave requests..."""
        # Query and filter logic
        
    @mcp.tool()
    def apply_leave(...) -> dict:
        """Submit a new leave request..."""
        # Validation and creation logic
```

### The 8 Capability Groups

#### 1. **Leave & Attendance** (`capabilities/leave.py`)
- **Tools:** ~6 tools
- **Functions:**
  - Get leave balance (annual, sick, casual, comp-off)
  - List/apply/cancel leave requests
  - Get attendance records
  - List holidays
- **Data:** `LeaveBalance`, `LeaveRequest`, `AttendanceRecord`, `Holiday`

#### 2. **Benefits & Compensation** (`capabilities/benefits.py`)
- **Tools:** ~7 tools
- **Functions:**
  - Get compensation summary
  - List benefits catalog
  - Get payslip for employee & month
  - Get tax declarations
  - Submit expense reimbursement
- **Data:** `Compensation`, `Benefit`, `Payslip`, `TaxDeclaration`, `Expense`

#### 3. **Employee Lifecycle** (`capabilities/lifecycle.py`)
- **Tools:** ~8 tools
- **Functions:**
  - Get employee profile
  - Initiate onboarding/offboarding
  - List onboarding/offboarding cases
  - Track transfer requests
  - Update employee directory
- **Data:** `Employee`, `OnboardingCase`, `OffboardingCase`, `TransferRequest`

#### 4. **Learning & Development** (`capabilities/learning.py`)
- **Tools:** ~6 tools
- **Functions:**
  - List course catalog
  - Enroll in courses
  - Get learning history
  - Get learning recommendations
  - Track skill development
- **Data:** `Course`, `Enrollment`, `Goal`

#### 5. **Performance Management** (`capabilities/performance.py`)
- **Tools:** ~5 tools
- **Functions:**
  - Get review cycles
  - Initiate self-assessment
  - Submit peer feedback
  - Track performance goals
  - Get performance history
- **Data:** `ReviewCycle`, `PerformanceReview`, `Goal`

#### 6. **Travel & Expense** (`capabilities/travel.py`)
- **Tools:** ~5 tools
- **Functions:**
  - Get travel policy
  - Submit travel request
  - Submit expense report
  - Get reimbursement status
  - Track travel bookings
- **Data:** `TravelPolicy`, `Expense`

#### 7. **HR Policy Search** (`capabilities/policy.py`)
- **Tools:** ~2 tools
- **Functions:**
  - Full-text search over policies
  - Summarize policy matches
- **Data:** `Policy`
- **Special:** Text search + LLM summarization

#### 8. **HR FAQ** (`capabilities/faq.py`)
- **Tools:** ~2 tools
- **Functions:**
  - Search FAQ by keyword
  - Get FAQ by category
- **Data:** `FAQ`

### Capability Module Assembly

**File:** `src/hr_mcp/server.py`

```python
def build_server() -> FastMCP:
    mcp = FastMCP(
        "hr-system",
        instructions="Mock HR system...",
        transport_security=_transport_security(),
    )
    # Register all capability modules
    for module in (
        leave, benefits, lifecycle, learning,
        performance, travel, policy, faq,
        resources, prompts,
    ):
        module.register(mcp)
    return mcp
```

---

## Transport & Networking

### MCP Protocol Over Streamable HTTP

**Transport Stack:**

```
Client Request
    ↓
HTTP POST /mcp
    ↓
Uvicorn ASGI Handler
    ↓
Starlette Router
    ↓
Middleware Chain
    ├─ BearerAuthMiddleware (token validation)
    └─ TransportSecurityMiddleware (DNS rebinding check)
    ↓
FastMCP Streamable HTTP Handler
    ↓
Tool Resolution & Execution
    ↓
JSON Response
    ↓
HTTP 200 OK
```

### Health Check Endpoint

- **Endpoint:** `GET /healthz`
- **Response:** `200 OK` with body `"ok"`
- **Purpose:** PaaS platform probes (Render, Fly.io, Cloud Run)
- **Bypasses:** Authentication middleware (always accessible)

### ASGI Application Building

**File:** `src/hr_mcp/__main__.py`

```python
def _build_app():
    mcp = build_server()  # FastMCP instance
    app = mcp.streamable_http_app()  # Get ASGI app
    
    # Add health check route
    app.router.routes.append(Route("/healthz", healthz, methods=["GET"]))
    
    # Add authentication middleware
    app.add_middleware(BearerAuthMiddleware, token=settings.auth_token)
    
    return app
```

---

## Configuration & Environment

### Environment Variables

**File:** `src/hr_mcp/config.py`

| Variable | Default | Purpose |
|----------|---------|---------|
| `HR_MCP_HOST` | `0.0.0.0` | Server bind address |
| `HR_MCP_PORT` or `PORT` | `8765` | Server port (PORT honored first for PaaS) |
| `HR_MCP_LOG_LEVEL` | `INFO` | Logging verbosity (DEBUG, INFO, WARNING, ERROR) |
| `HR_MCP_AUTH_TOKEN` | `""` (empty) | Bearer token for auth (disabled if empty) |
| `HR_MCP_ALLOWED_HOSTS` | `""` (empty) | Comma-separated hosts for DNS rebinding protection |

### Settings Dataclass

```python
@dataclass(frozen=True)
class Settings:
    host: str = "0.0.0.0"
    port: int = 8765
    log_level: str = "INFO"
    auth_token: str = ""
    allowed_hosts: tuple[str, ...] = ()

settings = load_settings()  # Global singleton
```

### Configuration Resolution

**Port Resolution Priority:**
1. `PORT` environment variable (PaaS standard)
2. `HR_MCP_PORT` environment variable
3. Default `8765`

**Allowed Hosts Resolution:**
- CSV parsing of `HR_MCP_ALLOWED_HOSTS`
- Empty tuple if not set (disables DNS rebinding protection)

---

## Deployment Architecture

### Local Development

```bash
# Install
pip install -e .

# Run
python run.py

# Access
# MCP Endpoint: http://127.0.0.1:8765/mcp
# Health Check: http://127.0.0.1:8765/healthz
```

### Docker Deployment

**Dockerfile (typical structure):**
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY . .
RUN pip install -e .
EXPOSE 8765
CMD ["python", "-m", "hr_mcp"]
```

### PaaS Deployment (Render, Fly.io, Cloud Run)

**Blueprint File:** `render.yaml`

Key considerations:
- Uses `PORT` environment variable (standard for PaaS)
- Health checks via `/healthz` endpoint
- Environment variables for auth and allowed hosts
- Automatic restart on crash

**Render Deployment Example:**

```yaml
services:
  - type: web
    name: hr-system
    runtime: python
    pythonVersion: "3.10"
    buildCommand: "pip install -e ."
    startCommand: "python -m hr_mcp"
    envVars:
      - key: HR_MCP_ALLOWED_HOSTS
        value: hr-mcp.onrender.com
      - key: HR_MCP_AUTH_TOKEN
        generateValue: true  # Auto-generate secure token
```

### Security Configuration for Production

1. **Set Bearer Token:**
   ```bash
   export HR_MCP_AUTH_TOKEN=<secure-random-token>
   ```

2. **Set Allowed Hosts (DNS rebinding protection):**
   ```bash
   export HR_MCP_ALLOWED_HOSTS=hr-mcp.onrender.com,api.example.com
   ```

3. **Client Registration with Token:**
   ```json
   {
     "mcpServers": {
       "hr-system": {
         "url": "https://hr-mcp.onrender.com/mcp",
         "headers": {
           "Authorization": "Bearer YOUR_TOKEN_FROM_RENDER"
         }
       }
     }
   }
   ```

---

## Development Workflow

### Adding a New Tool

1. **Identify Capability Group** (or create new module)
   - Example: Adding a new leave approval workflow → `capabilities/leave.py`

2. **Define Data Model** (if needed)
   - Add to `src/hr_mcp/data/models.py`
   - Use Pydantic for validation

3. **Add to Store** (if needed)
   - Add collection to `src/hr_mcp/data/Store` class
   - Add ID generator if needed

4. **Register Tool** in capability module:
   ```python
   def register(mcp: FastMCP) -> None:
       @mcp.tool()
       def my_new_tool(param1: str, param2: int) -> dict:
           """Tool description for LLM."""
           # Implementation
           return {"result": ...}
   ```

5. **Seed Data** (if needed)
   - Add sample data to `src/hr_mcp/data/seed.py`

6. **Test**
   - Run locally: `python run.py`
   - Inspect with MCP Inspector: `npx @modelcontextprotocol/inspector`
   - Test endpoint: `http://127.0.0.1:8765/mcp`

### Adding a New Capability Module

1. **Create File:** `capabilities/newcapability.py`

2. **Implement Pattern:**
   ```python
   from mcp.server.fastmcp import FastMCP
   from hr_mcp.data.store import store
   
   def register(mcp: FastMCP) -> None:
       @mcp.tool()
       def tool1(...) -> ...:
           """..."""
   ```

3. **Register in `server.py`:**
   ```python
   from hr_mcp.capabilities import newcapability
   
   for module in (..., newcapability, ...):
       module.register(mcp)
   ```

4. **Add Data Models** (if needed)
   - Update `src/hr_mcp/data/models.py`
   - Update `Store` class in `src/hr_mcp/data/store.py`

### Testing Workflow

**Manual Testing:**
```bash
# Start server
python run.py

# In another terminal, use MCP Inspector
npx @modelcontextprotocol/inspector

# Select "Streamable HTTP" and URL http://127.0.0.1:8765/mcp
```

**Programmatic Testing:**
```python
import httpx

client = httpx.Client()
response = client.post(
    "http://127.0.0.1:8765/mcp",
    json={"jsonrpc": "2.0", "method": "tools/list", "id": 1}
)
print(response.json())
```

---

## Integration Points

### 1. Claude Desktop / Claude Code Integration

**Configuration File:** `~/.config/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "hr-system": {
      "url": "http://127.0.0.1:8765/mcp"
    }
  }
}
```

**Usage in Claude:**
```
User: "What's the leave balance for employee E001?"
Claude: [Uses get_leave_balance tool]
```

### 2. Custom Agent Integration

**Example: Python Agent**
```python
import httpx
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters

# For HTTP transport
async with ClientSession(
    ClientServerParameters(
        url="http://127.0.0.1:8765/mcp"
    )
) as session:
    tools = await session.list_tools()
    result = await session.call_tool("get_leave_balance", {"employee_id": "E001"})
```

### 3. HRIS System Integration

Currently: **Mock in-memory data**

Migration Path:
- Replace `src/hr_mcp/data/store.py` with API client
- Keep `models.py` unchanged
- Capability modules continue working without changes
- Example: Workday API client, SAP SuccessFactors, etc.

```python
# Future: Real HRIS integration
class Store:
    def __init__(self, hris_client: HrisClient):
        self.hris = hris_client
    
    def get_employee(self, employee_id: str):
        return self.hris.api.employees.get(employee_id)
```

---

## Security Architecture

### Authentication Layer

**File:** `src/hr_mcp/auth.py`

```python
class BearerAuthMiddleware:
    """Enforces Bearer token validation on /mcp endpoint."""
    
    def __call__(self, request):
        if request.url.path == "/mcp" and self.token:
            auth_header = request.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                return Response("Unauthorized", status_code=401)
            token = auth_header[7:]
            if token != self.token:
                return Response("Invalid token", status_code=401)
        return next(request)
```

**Characteristics:**
- Token-per-request validation
- Disabled when `HR_MCP_AUTH_TOKEN` is empty (dev mode)
- `/healthz` always bypasses auth (health checks don't require token)

### Transport Security

**DNS Rebinding Protection:** Prevents unauthorized access via DNS hijacking

```python
def _transport_security() -> TransportSecuritySettings:
    if not settings.allowed_hosts:
        # Dev mode: disable for localhost
        return TransportSecuritySettings(
            enable_dns_rebinding_protection=False
        )
    # Production: whitelist domains
    return TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=list(settings.allowed_hosts),
    )
```

### Data Security Considerations

**Current State (Development):**
- Data is in-memory and not encrypted
- Resets on server restart
- No audit logging

**Production Recommendations:**
1. Add audit logging for all data access
2. Integrate with identity provider (OAuth 2.0, SAML)
3. Use persistent encrypted storage (PostgreSQL + TDE)
4. Implement row-level security (RLS)
5. Add rate limiting
6. Use HTTPS only

---

## Scalability & Future Considerations

### Current Limitations

| Limitation | Impact | Mitigation |
|-----------|--------|-----------|
| **Single Process** | Only one server instance | Horizontal scaling via load balancer |
| **In-Memory Store** | Data lost on restart | Switch to PostgreSQL/Redis |
| **No Persistence** | Can't track changes | Add audit log to persistent storage |
| **No Caching** | Repeated queries | Add Redis layer |

### Scaling Strategies

#### **Phase 1: Current State** (Development & Testing)
- Single server process
- In-memory data
- Suitable for: Prototyping, demos, small-scale testing

#### **Phase 2: Horizontal Scaling** (Production Beta)
- Multiple server instances behind load balancer
- Shared session store (Redis)
- Persistent database (PostgreSQL)
- Suitable for: 100-1000 concurrent users

```
                    ┌──────────────┐
                    │ Load Balancer│
                    └──────┬───────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
    ┌───▼───┐          ┌───▼───┐         ┌───▼───┐
    │Server 1│          │Server 2│        │Server 3│
    └───┬───┘          └───┬───┘         └───┬───┘
        │                  │                  │
        └──────────────────┼──────────────────┘
                           │
                    ┌──────▼────────┐
                    │  PostgreSQL   │
                    │  Redis Cache  │
                    └───────────────┘
```

#### **Phase 3: Enterprise Scale** (Production)
- Kubernetes deployment
- Distributed tracing
- Advanced monitoring
- Multi-region failover
- Suitable for: 10K+ concurrent users

### Future Feature Roadmap

1. **Real HRIS Integration**
   - Workday, SAP SuccessFactors, BambooHR
   - OAuth 2.0 for employee authentication

2. **Advanced Analytics**
   - Employee engagement metrics
   - Predictive analytics (attrition, performance)
   - BI integration

3. **Workflow Automation**
   - Approval workflows
   - Email notifications
   - Slack/Teams integration

4. **Enhanced Search**
   - Elasticsearch for full-text policy search
   - Semantic search on FAQ

5. **Multi-Tenant Support**
   - Organization isolation
   - Custom branding
   - Per-tenant data encryption

6. **Mobile API**
   - Native mobile app
   - RESTful API alongside MCP

---

## Quick Reference

### File Structure at a Glance

```
src/hr_mcp/
├── __main__.py          → CLI entry, builds ASGI app
├── server.py            → FastMCP assembly, capability registration
├── config.py            → Environment variable parsing
├── auth.py              → Bearer token middleware
├── capabilities/        → 8 feature modules (all follow same pattern)
│   └── leave.py         → Example: ~6 tools for leave management
└── data/
    ├── models.py        → Pydantic data models
    ├── store.py         → In-memory store singleton
    └── seed.py          → Initialization with mock data
```

### Key Classes & Patterns

| Class | Location | Purpose |
|-------|----------|---------|
| `Store` | `data/store.py` | Singleton data container |
| `Settings` | `config.py` | Configuration dataclass |
| `FastMCP` | `mcp` library | MCP server framework |
| `BearerAuthMiddleware` | `auth.py` | Token validation |

### Common Development Tasks

| Task | Command/File |
|------|--------------|
| Start server | `python run.py` |
| Inspect tools | `npx @modelcontextprotocol/inspector` |
| Add new tool | Create `@mcp.tool()` in capability module |
| Add new data model | Add class to `data/models.py` + `Store` |
| Configure auth | Set `HR_MCP_AUTH_TOKEN` env var |
| Deploy to Render | Push to GitHub + Render detects `render.yaml` |

---

## Document Revisions

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-08-14 | Initial architecture document |

---

**Document Status:** Complete  
**Audience:** Development team, architects, integration partners  
**Next Steps:** Review with team, incorporate feedback, update as architecture evolves
