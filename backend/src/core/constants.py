"""业务常量（角色等），与 api-contracts.md / 前端 UserRole 对齐。"""

ROLE_EMPLOYEE = "employee"
ROLE_AGENT = "agent"
ROLE_ADMIN = "admin"

ALL_ROLES = frozenset({ROLE_EMPLOYEE, ROLE_AGENT, ROLE_ADMIN})
