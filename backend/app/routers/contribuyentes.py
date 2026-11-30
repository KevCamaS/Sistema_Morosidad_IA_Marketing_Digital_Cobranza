# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends, Query

from app.auth import get_current_user
from app.database import Usuario, fetch_contribuyentes

router = APIRouter(prefix="/api/contribuyentes", tags=["contribuyentes"])


@router.get("")
def list_contribuyentes(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    user: Usuario = Depends(get_current_user),
):
    return fetch_contribuyentes(page=page, page_size=page_size)
