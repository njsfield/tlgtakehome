import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from routes import inventory
from routes import booking
from routes import member
from settings import settings

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(inventory.router)
app.include_router(booking.router)
app.include_router(member.router)


@app.exception_handler(UnicodeDecodeError)
async def invalid_cursor_handler(request: Request, exc: UnicodeDecodeError):
    return JSONResponse(status_code=400, content={"detail": {"code": "INVALID_CURSOR"}})


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(status_code=400, content={"detail": {"code": "INVALID_CURSOR"}})


if __name__ == "__main__":
    uvicorn.run("main:app", host=settings.host, port=settings.port, reload=True)
