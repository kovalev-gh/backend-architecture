from typing import Callable, Type, List, Tuple
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse

registry: List[Tuple[Type[Exception], Callable]] = []

def add_exception_handler(exc_type: Type[Exception]):
    def decorator(handler: Callable):
        registry.append((exc_type, handler))
        return handler
    return decorator

@add_exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )
