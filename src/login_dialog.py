from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QVBoxLayout,
)

from .crypto import DecryptError
from .vault import Vault


class LoginDialog(QDialog):
    def __init__(self, vault_path: Path, parent=None):
        super().__init__(parent)
        self.vault_path = vault_path
        self.vault: Vault | None = None
        self._is_new = not vault_path.exists()

        self.setWindowTitle("CyberVault")
        self.setModal(True)
        self.setMinimumWidth(380)

        layout = QVBoxLayout(self)

        if self._is_new:
            layout.addWidget(QLabel("新規ボルトを作成します。マスターパスワードを設定してください。"))
        else:
            layout.addWidget(QLabel(f"ボルト: {vault_path.name}\nマスターパスワードを入力してください。"))

        form = QFormLayout()
        self.pw_edit = QLineEdit()
        self.pw_edit.setEchoMode(QLineEdit.Password)
        form.addRow("パスワード:", self.pw_edit)

        if self._is_new:
            self.pw_confirm = QLineEdit()
            self.pw_confirm.setEchoMode(QLineEdit.Password)
            form.addRow("確認入力:", self.pw_confirm)
        else:
            self.pw_confirm = None

        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.pw_edit.setFocus()

    def _on_accept(self) -> None:
        pw = self.pw_edit.text()
        if not pw:
            QMessageBox.warning(self, "CyberVault", "パスワードを入力してください。")
            return

        if self._is_new:
            assert self.pw_confirm is not None
            if pw != self.pw_confirm.text():
                QMessageBox.warning(self, "CyberVault", "確認入力が一致しません。")
                return
            if len(pw) < 4:
                QMessageBox.warning(self, "CyberVault", "パスワードは4文字以上にしてください。")
                return
            self.vault = Vault.create(self.vault_path, pw)
        else:
            try:
                self.vault = Vault.open(self.vault_path, pw)
            except DecryptError:
                QMessageBox.critical(self, "CyberVault", "パスワードが違うか、ファイルが破損しています。")
                self.pw_edit.selectAll()
                self.pw_edit.setFocus()
                return
            except Exception as exc:
                QMessageBox.critical(self, "CyberVault", f"読み込みに失敗しました:\n{exc}")
                return

        self.accept()
