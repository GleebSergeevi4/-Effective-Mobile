# -*- coding: utf-8 -*-
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.users.router import router as users_router
from app.rbac.router import router as rbac_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    pass

app = FastAPI(
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users_router)
app.include_router(rbac_router)

@app.get("/", tags=["Root"])
async def read_root():
    return {
        "Версия" : "1.0",
        "Состояние" : "Работаем"
    }

