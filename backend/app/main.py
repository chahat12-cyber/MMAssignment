from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from .exceptions import http_error_handler
from .routers.auth import router as auth_router
from .routers.health import router as health_router
from .routers.sales import router as sales_router

app = FastAPI(title="Retail Sales Analytics")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def request_log(request: Request, call_next):
    response = await call_next(request)
    print(
        f"{request.method} {request.url.path} status={response.status_code}",
        flush=True,
    )
    return response

app.add_exception_handler(HTTPException, http_error_handler)
app.include_router(auth_router)
app.include_router(health_router)
app.include_router(sales_router)
