from __future__ import annotations

import json
import os
import uuid
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional

from . import crypto


def default_vault_path() -> Path:
    base = Path.home() / "Library" / "Application Support" / "CyberVault"
    base.mkdir(parents=True, exist_ok=True)
    return base / "vault.cv"


@dataclass
class Entry:
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    title: str = ""
    account: str = ""
    password: str = ""
    url: str = ""
    note: str = ""


@dataclass
class Folder:
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    name: str = "新規フォルダ"
    folders: list["Folder"] = field(default_factory=list)
    entries: list[Entry] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "folders": [f.to_dict() for f in self.folders],
            "entries": [asdict(e) for e in self.entries],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Folder":
        return cls(
            id=data.get("id", uuid.uuid4().hex),
            name=data.get("name", ""),
            folders=[cls.from_dict(f) for f in data.get("folders", [])],
            entries=[Entry(**e) for e in data.get("entries", [])],
        )


class Vault:
    def __init__(self, path: Path, password: str, root: Optional[Folder] = None):
        self.path = path
        self._password = password
        self.root = root if root is not None else Folder(name="root")

    @classmethod
    def create(cls, path: Path, password: str) -> "Vault":
        v = cls(path, password)
        v.save()
        return v

    @classmethod
    def open(cls, path: Path, password: str) -> "Vault":
        blob = path.read_bytes()
        plain = crypto.decrypt(blob, password)
        data = json.loads(plain.decode("utf-8"))
        return cls(path, password, Folder.from_dict(data["root"]))

    def save(self) -> None:
        data = {"version": 1, "root": self.root.to_dict()}
        plain = json.dumps(data, ensure_ascii=False).encode("utf-8")
        blob = crypto.encrypt(plain, self._password)
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_bytes(blob)
        os.replace(tmp, self.path)

    def change_password(self, new_password: str) -> None:
        self._password = new_password
        self.save()
