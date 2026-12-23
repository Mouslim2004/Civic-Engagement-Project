from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from database import create_db_and_tables


app = FastAPI(dependencies=[Depends(create_db_and_tables, scope="lifespan")])

origins = [
    "http://localhost.tiangolo.com",
    "https://localhost.tiangolo.com",
    "http://localhost",
    "http://localhost:8080",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)





