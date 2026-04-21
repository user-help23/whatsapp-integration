from fastapi import FastAPI
from order_routes import router as order_router

app = FastAPI(title="Beegee Order API")
app.include_router(order_router)
