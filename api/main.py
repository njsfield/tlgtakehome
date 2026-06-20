from fastapi import FastAPI
from routes import inventory

app = FastAPI()

app.include_router(inventory.router)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
