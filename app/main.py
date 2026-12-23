"""Точка входа FastAPI."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .auth import router as auth_router
from .tasks import router as tasks_router

app = FastAPI(title="Task Tracker", version="1.0.0")
app.include_router(auth_router)
app.include_router(tasks_router)


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    # Не возвращаем raw input: среди входных данных может быть пароль.
    errors = [
        {"loc": error["loc"], "msg": error["msg"], "type": error["type"]}
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": errors})
