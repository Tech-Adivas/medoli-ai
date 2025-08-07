"""Simple permissions utilities for FastAPI routes.
Provides:
- Permission enum listing common permissions used by advanced ecosystem routes
- require_auth decorator that checks a user's permissions list injected via FastAPI dependency
"""

from enum import Enum
from typing import List, Callable, Any, Awaitable, Optional
from fastapi import HTTPException
import inspect

class Permission(str, Enum):
    """Application permissions (extend as needed)."""

    AI_CONSULTATION = "ai_consultation"
    VIEW_SYSTEM_INFO = "view_system_info"
    VIEW_AI_ANALYSIS = "view_ai_analysis"
    ADMIN_ACCESS = "admin_access"

# ---------------------------------------------------------------------------
# Decorator
# ---------------------------------------------------------------------------

def require_auth(required_permissions: Optional[List[Permission]] = None) -> Callable[[Callable[..., Awaitable[Any]]], Callable[..., Awaitable[Any]]]:
    """Decorator for FastAPI endpoints to enforce authentication & permissions.

    Usage::

        @router.get("/secured-endpoint")
        @require_auth([Permission.ADMIN_ACCESS])
        async def secured_endpoint(user = Depends(get_current_user),
                                   permissions = Depends(get_user_permissions)):
            ...
    """

    def decorator(func: Callable[..., Awaitable[Any]]) -> Callable[..., Awaitable[Any]]:
        if inspect.iscoroutinefunction(func):
            async def wrapper(*args, **kwargs):
                # Expect that upstream dependencies injected `permissions` or `user`.
                perms = kwargs.get("permissions")
                if required_permissions:
                    if not perms:
                        raise HTTPException(status_code=403, detail="Permissions not provided")
                    # perms may be list[str] or list[Permission]
                    perms_values = [p.value if isinstance(p, Permission) else str(p) for p in perms]
                    for rp in required_permissions:
                        if rp.value not in perms_values:
                            raise HTTPException(status_code=403, detail=f"Permission {rp.value} required")
                return await func(*args, **kwargs)
        else:
            def wrapper(*args, **kwargs):  # type: ignore
                perms = kwargs.get("permissions")
                if required_permissions:
                    if not perms:
                        raise HTTPException(status_code=403, detail="Permissions not provided")
                    perms_values = [p.value if isinstance(p, Permission) else str(p) for p in perms]
                    for rp in required_permissions:
                        if rp.value not in perms_values:
                            raise HTTPException(status_code=403, detail=f"Permission {rp.value} required")
                return func(*args, **kwargs)
        return wrapper

    return decorator 