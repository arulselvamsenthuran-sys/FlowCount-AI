import logging
from time import perf_counter

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.api.models import Health
from app.api.analysis import router, UploadLimit
from app.services.jobs import lifespan, config

settings = config
log = logging.getLogger("uvicorn.error")
dev = settings.environment == "development"
app = FastAPI(lifespan=lifespan, title="FlowCount AI", openapi_url="/openapi.json" if dev else None)
app.include_router(router)
app.add_middleware(UploadLimit)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[str(url).rstrip("/") for url in settings.allowed_origins],
    allow_methods=["GET","POST","DELETE"],
    allow_headers=["Authorization","Content-Type","Range"],
)


def error(status: int, message: str):
    return JSONResponse({"error": {"message": message}}, status_code=status)


@app.exception_handler(HTTPException)
async def http_error(request, exc):
    return error(exc.status_code, "Not found" if exc.status_code == 404 else "Request failed")


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return error(422, "Invalid request")


@app.middleware("http")
async def protect(request: Request, call_next):
    start = perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        log.error("Request failed")
        response = error(500, "Internal server error")
    response.headers.update({
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Cache-Control": "no-store",
        "Referrer-Policy": "no-referrer",
    })
    log.info("%s %s %.1fms", request.method, response.status_code, 1000 * (perf_counter() - start))
    return response


@app.get("/api/v1/health")
def health() -> Health:
    return Health()



@app.get("/api/v1/ready")
async def ready(request: Request):
    jobs = request.app.state.jobs
    if jobs.ready and jobs.process and jobs.process.is_alive():
        return {"status": "ready"}
    return JSONResponse({"status": "warming"}, status_code=503, headers={"Retry-After": "5"})
