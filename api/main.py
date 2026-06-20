import uvicorn
from fastapi import FastAPI
from routes import inventory
from routes import booking
from routes import member
from settings import settings

app = FastAPI()

app.include_router(inventory.router)
app.include_router(booking.router)
app.include_router(member.router)

if __name__ == "__main__":
    uvicorn.run("main:app", host=settings.host, port=settings.port, reload=True)
