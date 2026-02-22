from fastapi import FastAPI
from scalar_fastapi import get_scalar_api_reference

from app.router.books import books_router
from app.router.borrowing_history import borrowing_router
from app.router.members import members_router

app = FastAPI()

app.include_router(router=books_router)
app.include_router(router=members_router)
app.include_router(router=borrowing_router)


@app.get("/scalar")
def get_scalar():
    return get_scalar_api_reference(openapi_url=app.openapi_url)
