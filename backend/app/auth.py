import csv
import os
from dataclasses import dataclass
from fastapi import Depends, Header, HTTPException

USERS_FILE = os.getenv("USERS_CSV", "/app/data/users.csv")

@dataclass(frozen=True)
class User:
    username: str
    role: str
    region: str | None
    token: str

def load_users():
    users = {}
    try:
        with open(USERS_FILE, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                user = User(row["username"], row["role"], row["region"] or None, row["password"])
                users[row["username"]] = user
                users[row["password"]] = user
    except FileNotFoundError:
        users = {
            "admin": User("admin", "admin", None, "admin"),
            "north123": User("north_mgr", "regional_manager", "North", "north123"),
            "south123": User("south_mgr", "regional_manager", "South", "south123"),
            "west123": User("west_mgr", "regional_manager", "West", "west123"),
        }
    return users

USERS = load_users()

async def get_user(authorization: str | None = Header(default=None)):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Bearer authentication is required")
    token = authorization.split(" ", 1)[1].strip()
    user = USERS.get(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    return user

def effective_region(region: str | None, user: User) -> str | None:
    if user.role == "regional_manager":
        if region and region.lower() != user.region.lower():
            raise HTTPException(
                status_code=403,
                detail="Regional managers may only access their own region",
            )
        return user.region
    return region
