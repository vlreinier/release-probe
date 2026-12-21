"""The application can prove that a new key alone opens the original marker."""

from __future__ import annotations

import json
import os
import secrets
import subprocess
import sys
from pathlib import Path

from terp.core import ADMIN

from app.modules.proofs.module import module


def test_only_administrators_have_access() -> None:
    assert module.policy.authenticated
    assert module.policy.read_requirement.min_rank == ADMIN.rank
    assert module.policy.write_requirement.min_rank == ADMIN.rank


# Each API process imports the real app and settings with just the keys for that
# phase. The regular CLI runs in its own process too, as it does on a new host.
_API = """
import json, os, sys
from fastapi.testclient import TestClient
from app.main import app

with TestClient(app) as client:
    path = "/api/v1/proofs/"
    assert client.get(path).status_code == 401
    assert client.post(path).status_code == 401
    login = client.post("/api/v1/auth/login", json={
        "email": "operator@example.invalid", "password": os.environ["TERP_USER_PASSWORD"]
    })
    login.raise_for_status()
    client.headers["Authorization"] = "Bearer " + login.json()["access_token"]
    if sys.argv[1] == "plant":
        made = client.post(path)
        assert made.status_code == 201
        assert made.json() == client.get(path).json()
    answer = client.get(path)
    answer.raise_for_status()
    print(json.dumps(answer.json()))
"""


def test_restore_needs_the_new_key_and_the_same_nonempty_marker(tmp_path: Path) -> None:
    old_key = secrets.token_urlsafe(48)
    env = dict(
        os.environ,
        DATABASE_URL=f"sqlite:///{tmp_path / 'restore.db'}",
        SECRET_KEY=old_key,
        SECRET_KEY_DECRYPT_FALLBACKS="",
        SECRET_KEY_FALLBACKS="",
        TERP_USER_PASSWORD=secrets.token_urlsafe(32) + "Aa1!",
    )

    def run(*command: str) -> str:
        return subprocess.run(
            command, env=env, check=True, stdout=subprocess.PIPE, text=True, timeout=60
        ).stdout

    def read(action: str = "check") -> dict:
        return json.loads(run(sys.executable, "-c", _API, action).splitlines()[-1])

    run("terp", "migrate", "upgrade")
    run("terp", "user", "create", "operator@example.invalid", "--role", "admin")
    empty = {"count": 0, "digest": ""}
    assert read() == empty
    first = read("plant")
    assert set(first) == {"count", "digest"}
    assert first["count"] == 1
    assert len(bytes.fromhex(first["digest"])) == 32
    env["SECRET_KEY"] = secrets.token_urlsafe(48)
    assert read() == empty
    env["SECRET_KEY_DECRYPT_FALLBACKS"] = old_key
    assert read() == empty
    run("terp", "secrets", "reseal", "--format", "json")
    env["SECRET_KEY_DECRYPT_FALLBACKS"] = ""
    assert read() == first
    env["SECRET_KEY"] = old_key
    assert read() == empty
