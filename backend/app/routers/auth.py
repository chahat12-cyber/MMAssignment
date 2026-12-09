import csv
from pathlib import Path

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

@router.post("/token")
async def login(username: str, password: str):
    users_file = Path("/app/data/users.csv")
    if not users_file.exists():
        users_file = Path(__file__).resolve().parents[4] / "Assignment-Dataset/data/users.csv"
    if users_file.exists():
        with users_file.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["username"] == username and row["password"] == password:
                    return {
                        "access_token": password,
                        "token_type": "bearer",
                        "role": row["role"],
                        "region": row["region"] or None,
                    }
    raise HTTPException(status_code=401, detail="Invalid username or password")
