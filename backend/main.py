from fastapi import FastAPI

from auth.routes import router as auth_router
from categories.routes import router as categories_router
from dashboard.routes import router as dashboard_router
from products.routes import router as products_router
from sales.routes import router as sales_router
from stock_movements.routes import router as stock_movements_router
from suppliers.routes import router as suppliers_router

app = FastAPI(
    title="Inventory and Sales Tracker API",
    version="1.0.0",
)

app.include_router(auth_router)
app.include_router(categories_router)
app.include_router(dashboard_router)
app.include_router(products_router)
app.include_router(sales_router)
app.include_router(stock_movements_router)
app.include_router(suppliers_router)


@app.get("/")
def home():
    return {"message": "Inventory and Sales Tracker API is running"}