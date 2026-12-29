from fastapi import FastAPI

from app.routers.incidents import router


app = FastAPI(title="IncidentIQ", version="0.1.0")
app.include_router(router, prefix="/api/v1")


@app.get('/health')
async def health():
    return {"status":"ok"}