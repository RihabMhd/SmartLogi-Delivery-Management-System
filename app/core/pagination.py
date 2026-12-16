import math
from typing import Generic, TypeVar

from fastapi import Query
from pydantic import BaseModel

T = TypeVar("T")


class PaginationParams:
    def __init__(self, page: int = Query(1, ge=1, description="Numéro de page"), size: int = Query(10, ge=1, le=100, description="Éléments par page"), sort: str = Query("id", description="Colonne de tri")):
        self.page = page
        self.size = size
        self.sort = sort


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    size: int
    pages: int


def creer_page(items: list[T], total: int, params: PaginationParams) -> Page[T]:
    pages = math.ceil(total / params.size) if total else 0
    return Page(items=items, total=total, page=params.page, size=params.size, pages=pages)