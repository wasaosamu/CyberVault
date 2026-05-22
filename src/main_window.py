from __future__ import annotations

import secrets
import string
import webbrowser
from typing import Optional

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QAction, QGuiApplication, QKeySequence
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QStatusBar,
    QStyle,
    QToolBar,
    QToolButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .vault import Entry, Folder, Vault

ROLE_KIND = Qt.UserRole
ROLE_REF = Qt.UserRole + 1


def _generate_password(length: int = 16) -> str:
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+[]{}"
    return "".join(secrets.choice(alphabet) for _ in range(length))


class MainWindow(QMainWindow):
    def __init__(self, vault: Vault):
        super().__init__()
        self.vault = vault
        self._current_entry: Optional[Entry] = None
        self._loading = False

        self.setWindowTitle(f"CyberVault - [{vault.path.name}]")
        self.resize(900, 580)

        self._build_actions()
        self._build_menubar()
        self._build_toolbar()
        self._build_central()
        self._build_statusbar()

        self._reload_tree()
        self._update_action_state()

    # ---------- Actions ----------
    def _build_actions(self) -> None:
        style = self.style()

        self.act_new_folder = QAction(
            style.standardIcon(QStyle.SP_DirIcon), "新規フォルダ(&F)", self
        )
        self.act_new_folder.triggered.connect(self._on_new_folder)

        self.act_new_entry = QAction(
            style.standardIcon(QStyle.SP_FileIcon), "新規項目(&I)", self
        )
        self.act_new_entry.setShortcut(QKeySequence.New)
        self.act_new_entry.triggered.connect(self._on_new_entry)

        self.act_delete = QAction(
            style.standardIcon(QStyle.SP_TrashIcon), "削除(&D)", self
        )
        self.act_delete.setShortcut(QKeySequence.Delete)
        self.act_delete.triggered.connect(self._on_delete)

        self.act_rename = QAction("名前変更(&R)", self)
        self.act_rename.setShortcut(Qt.Key_F2)
        self.act_rename.triggered.connect(self._on_rename)

        self.act_save = QAction(
            style.standardIcon(QStyle.SP_DialogSaveButton), "保存(&S)", self
        )
        self.act_save.setShortcut(QKeySequence.Save)
        self.act_save.triggered.connect(self._save_vault)

        self.act_quit = QAction("終了(&X)", self)
        self.act_quit.setShortcut(QKeySequence.Quit)
        self.act_quit.triggered.connect(self.close)

        self.act_copy_account = QAction(
            style.standardIcon(QStyle.SP_FileDialogContentsView),
            "アカウントIDをコピー(&A)",
            self,
        )
        self.act_copy_account.setShortcut("Ctrl+B")
        self.act_copy_account.triggered.connect(self._on_copy_account)

        self.act_copy_password = QAction(
            style.standardIcon(QStyle.SP_DialogApplyButton),
            "パスワードをコピー(&P)",
            self,
        )
        self.act_copy_password.setShortcut("Ctrl+Shift+C")
        self.act_copy_password.triggered.connect(self._on_copy_password)

        self.act_generate = QAction(
            style.standardIcon(QStyle.SP_BrowserReload),
            "パスワード生成(&G)",
            self,
        )
        self.act_generate.setShortcut("Ctrl+G")
        self.act_generate.triggered.connect(self._on_generate_password)

        self.act_open_url = QAction(
            style.standardIcon(QStyle.SP_ComputerIcon), "URLを開く(&U)", self
        )
        self.act_open_url.setShortcut("Ctrl+U")
        self.act_open_url.triggered.connect(self._on_open_url)

        self.act_toggle_pw = QAction("パスワードを表示(&V)", self)
        self.act_toggle_pw.setCheckable(True)
        self.act_toggle_pw.setShortcut("Ctrl+P")
        self.act_toggle_pw.toggled.connect(self._on_toggle_password)

        self.act_about = QAction("バージョン情報(&A)...", self)
        self.act_about.triggered.connect(self._on_about)

    def _build_menubar(self) -> None:
        mb = self.menuBar()
        m_file = mb.addMenu("ファイル(&F)")
        m_file.addAction(self.act_save)
        m_file.addSeparator()
        m_file.addAction(self.act_quit)

        m_edit = mb.addMenu("編集(&E)")
        m_edit.addAction(self.act_new_folder)
        m_edit.addAction(self.act_new_entry)
        m_edit.addSeparator()
        m_edit.addAction(self.act_rename)
        m_edit.addAction(self.act_delete)

        m_view = mb.addMenu("表示(&V)")
        m_view.addAction(self.act_toggle_pw)

        m_tools = mb.addMenu("ツール(&T)")
        m_tools.addAction(self.act_generate)
        m_tools.addAction(self.act_copy_account)
        m_tools.addAction(self.act_copy_password)
        m_tools.addAction(self.act_open_url)

        m_help = mb.addMenu("ヘルプ(&H)")
        m_help.addAction(self.act_about)

    def _build_toolbar(self) -> None:
        tb = QToolBar("Main")
        tb.setMovable(False)
        tb.setIconSize(QSize(16, 16))
        tb.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.addToolBar(tb)

        tb.addAction(self.act_new_folder)
        tb.addAction(self.act_new_entry)
        tb.addAction(self.act_delete)
        tb.addSeparator()
        tb.addAction(self.act_save)
        tb.addSeparator()
        tb.addAction(self.act_copy_account)
        tb.addAction(self.act_copy_password)
        tb.addAction(self.act_generate)
        tb.addAction(self.act_open_url)
        tb.addSeparator()

        # search
        search_label = QLabel("  検索: ")
        tb.addWidget(search_label)
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("タイトル / ID / URL")
        self.search_edit.setMaximumWidth(220)
        self.search_edit.textChanged.connect(self._on_search)
        tb.addWidget(self.search_edit)

    def _build_central(self) -> None:
        central = QWidget()
        central.setObjectName("central")
        outer = QVBoxLayout(central)
        outer.setContentsMargins(4, 4, 4, 4)

        splitter = QSplitter(Qt.Horizontal)
        outer.addWidget(splitter)

        # --- Left: tree ---
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tree.currentItemChanged.connect(self._on_tree_selection)
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self._on_tree_context_menu)
        splitter.addWidget(self.tree)

        # --- Right: form (two groupboxes stacked) ---
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(6, 4, 4, 4)
        right_layout.setSpacing(8)

        # Account info group
        gb_info = QGroupBox("アカウント情報")
        info_form = QFormLayout(gb_info)
        info_form.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
        info_form.setHorizontalSpacing(8)
        info_form.setVerticalSpacing(6)

        self.title_edit = QLineEdit()
        self.account_edit = QLineEdit()
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.url_edit = QLineEdit()

        for w in (self.title_edit, self.account_edit, self.password_edit, self.url_edit):
            w.textEdited.connect(self._on_field_changed)

        # account row
        acc_row = QHBoxLayout()
        acc_row.setContentsMargins(0, 0, 0, 0)
        acc_row.addWidget(self.account_edit, 1)
        self.btn_copy_account = QPushButton("コピー")
        self.btn_copy_account.clicked.connect(self._on_copy_account)
        acc_row.addWidget(self.btn_copy_account)
        acc_wrap = QWidget()
        acc_wrap.setLayout(acc_row)

        # password row
        pw_row = QHBoxLayout()
        pw_row.setContentsMargins(0, 0, 0, 0)
        pw_row.addWidget(self.password_edit, 1)
        self.btn_toggle_pw = QPushButton("表示")
        self.btn_toggle_pw.setCheckable(True)
        self.btn_toggle_pw.toggled.connect(self._on_toggle_password)
        pw_row.addWidget(self.btn_toggle_pw)
        self.btn_copy_pw = QPushButton("コピー")
        self.btn_copy_pw.clicked.connect(self._on_copy_password)
        pw_row.addWidget(self.btn_copy_pw)
        self.btn_gen_pw = QPushButton("生成")
        self.btn_gen_pw.clicked.connect(self._on_generate_password)
        pw_row.addWidget(self.btn_gen_pw)
        pw_wrap = QWidget()
        pw_wrap.setLayout(pw_row)

        # url row
        url_row = QHBoxLayout()
        url_row.setContentsMargins(0, 0, 0, 0)
        url_row.addWidget(self.url_edit, 1)
        self.btn_open_url = QPushButton("開く")
        self.btn_open_url.clicked.connect(self._on_open_url)
        url_row.addWidget(self.btn_open_url)
        url_wrap = QWidget()
        url_wrap.setLayout(url_row)

        info_form.addRow("タイトル:", self.title_edit)
        info_form.addRow("アカウントID:", acc_wrap)
        info_form.addRow("パスワード:", pw_wrap)
        info_form.addRow("URL:", url_wrap)

        right_layout.addWidget(gb_info)

        # Memo group
        gb_memo = QGroupBox("メモ")
        memo_layout = QVBoxLayout(gb_memo)
        memo_layout.setContentsMargins(8, 6, 8, 8)
        self.note_edit = QPlainTextEdit()
        self.note_edit.textChanged.connect(self._on_field_changed)
        memo_layout.addWidget(self.note_edit)
        right_layout.addWidget(gb_memo, 1)

        splitter.addWidget(right)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([240, 660])

        self.setCentralWidget(central)
        self._entry_form_widgets = (
            self.title_edit, self.account_edit, self.password_edit, self.url_edit,
            self.note_edit, self.btn_toggle_pw, self.btn_copy_pw, self.btn_gen_pw,
            self.btn_copy_account, self.btn_open_url,
        )

    def _build_statusbar(self) -> None:
        bar = QStatusBar()
        self.setStatusBar(bar)
        self.lbl_count = QLabel("項目数: 0")
        self.lbl_message = QLabel("")
        self.lbl_message.setStyleSheet("color: #444;")
        bar.addWidget(self.lbl_message, 1)
        bar.addPermanentWidget(self.lbl_count)

    # ---------- State ----------
    def _set_form_enabled(self, enabled: bool) -> None:
        for w in self._entry_form_widgets:
            w.setEnabled(enabled)

    def _update_action_state(self) -> None:
        has_entry = self._current_entry is not None
        self.act_copy_account.setEnabled(has_entry)
        self.act_copy_password.setEnabled(has_entry)
        self.act_generate.setEnabled(has_entry)
        self.act_open_url.setEnabled(has_entry)
        item = self.tree.currentItem()
        can_modify = item is not None and item.data(0, ROLE_REF) is not self.vault.root
        self.act_delete.setEnabled(can_modify)
        self.act_rename.setEnabled(can_modify)
        # status bar count
        count = self._count_entries(self.vault.root)
        self.lbl_count.setText(f"項目数: {count}")

    def _count_entries(self, folder: Folder) -> int:
        total = len(folder.entries)
        for sub in folder.folders:
            total += self._count_entries(sub)
        return total

    # ---------- Tree ----------
    def _reload_tree(self, select_id: Optional[str] = None) -> None:
        self.tree.blockSignals(True)
        self.tree.clear()
        # root は表示しない。root の子要素をトップレベルに展開する。
        self._populate_folder(None, self.vault.root)
        self.tree.blockSignals(False)

        if select_id:
            self._select_by_id(select_id)
        self._update_action_state()

    def _populate_folder(self, parent_item: Optional[QTreeWidgetItem], folder: Folder) -> None:
        style = self.style()
        for sub in folder.folders:
            item = QTreeWidgetItem([sub.name])
            item.setIcon(0, style.standardIcon(QStyle.SP_DirIcon))
            item.setData(0, ROLE_KIND, "folder")
            item.setData(0, ROLE_REF, sub)
            if parent_item is None:
                self.tree.addTopLevelItem(item)
            else:
                parent_item.addChild(item)
            self._populate_folder(item, sub)
            item.setExpanded(True)
        for entry in folder.entries:
            item = QTreeWidgetItem([entry.title or "(無題)"])
            item.setIcon(0, style.standardIcon(QStyle.SP_FileIcon))
            item.setData(0, ROLE_KIND, "entry")
            item.setData(0, ROLE_REF, entry)
            if parent_item is None:
                self.tree.addTopLevelItem(item)
            else:
                parent_item.addChild(item)

    def _select_by_id(self, target_id: str) -> None:
        def walk(item: QTreeWidgetItem) -> bool:
            ref = item.data(0, ROLE_REF)
            if ref is not None and getattr(ref, "id", None) == target_id:
                self.tree.setCurrentItem(item)
                return True
            for i in range(item.childCount()):
                if walk(item.child(i)):
                    return True
            return False

        for i in range(self.tree.topLevelItemCount()):
            if walk(self.tree.topLevelItem(i)):
                return

    def _find_parent_folder(self, target) -> Optional[Folder]:
        def walk(folder: Folder) -> Optional[Folder]:
            if target in folder.folders or target in folder.entries:
                return folder
            for sub in folder.folders:
                result = walk(sub)
                if result is not None:
                    return result
            return None

        return walk(self.vault.root)

    # ---------- Selection ----------
    def _on_tree_selection(self, current: QTreeWidgetItem, _previous) -> None:
        if current is None:
            self._current_entry = None
            self._set_form_enabled(False)
            self._load_entry_into_form(None)
            self._update_action_state()
            return

        kind = current.data(0, ROLE_KIND)
        if kind == "entry":
            self._current_entry = current.data(0, ROLE_REF)
            self._set_form_enabled(True)
            self._load_entry_into_form(self._current_entry)
        else:
            self._current_entry = None
            self._set_form_enabled(False)
            self._load_entry_into_form(None)
        self._update_action_state()

    def _load_entry_into_form(self, entry: Optional[Entry]) -> None:
        self._loading = True
        if entry is None:
            self.title_edit.clear()
            self.account_edit.clear()
            self.password_edit.clear()
            self.url_edit.clear()
            self.note_edit.clear()
        else:
            self.title_edit.setText(entry.title)
            self.account_edit.setText(entry.account)
            self.password_edit.setText(entry.password)
            self.url_edit.setText(entry.url)
            self.note_edit.setPlainText(entry.note)
        self._loading = False

    def _on_field_changed(self, *_args) -> None:
        if self._loading or self._current_entry is None:
            return
        entry = self._current_entry
        entry.title = self.title_edit.text()
        entry.account = self.account_edit.text()
        entry.password = self.password_edit.text()
        entry.url = self.url_edit.text()
        entry.note = self.note_edit.toPlainText()
        item = self.tree.currentItem()
        if item is not None:
            item.setText(0, entry.title or "(無題)")

    # ---------- CRUD ----------
    def _target_folder_for_create(self, item: Optional[QTreeWidgetItem]) -> Folder:
        if item is None:
            return self.vault.root
        kind = item.data(0, ROLE_KIND)
        if kind == "folder":
            return item.data(0, ROLE_REF)
        entry = item.data(0, ROLE_REF)
        parent = self._find_parent_folder(entry)
        return parent or self.vault.root

    def _on_new_folder(self) -> None:
        item = self.tree.currentItem()
        target_folder = self._target_folder_for_create(item)
        name, ok = QInputDialog.getText(self, "新規フォルダ", "フォルダ名:")
        if not ok or not name.strip():
            return
        new_folder = Folder(name=name.strip())
        target_folder.folders.append(new_folder)
        self._save_vault()
        self._reload_tree(select_id=new_folder.id)

    def _on_new_entry(self) -> None:
        item = self.tree.currentItem()
        target_folder = self._target_folder_for_create(item)
        entry = Entry(title="新規項目")
        target_folder.entries.append(entry)
        self._save_vault()
        self._reload_tree(select_id=entry.id)
        self.title_edit.setFocus()
        self.title_edit.selectAll()

    def _on_delete(self) -> None:
        item = self.tree.currentItem()
        if item is None:
            return
        ref = item.data(0, ROLE_REF)
        if ref is self.vault.root:
            return
        parent_folder = self._find_parent_folder(ref)
        if parent_folder is None:
            return
        kind = item.data(0, ROLE_KIND)
        label = ref.name if kind == "folder" else (ref.title or "(無題)")
        if QMessageBox.question(
            self,
            "削除の確認",
            f"「{label}」を削除しますか？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        ) != QMessageBox.Yes:
            return
        if kind == "folder":
            parent_folder.folders.remove(ref)
        else:
            parent_folder.entries.remove(ref)
        self._save_vault()
        self._reload_tree()

    def _on_rename(self) -> None:
        item = self.tree.currentItem()
        if item is None:
            return
        ref = item.data(0, ROLE_REF)
        if ref is self.vault.root:
            return
        kind = item.data(0, ROLE_KIND)
        current = ref.name if kind == "folder" else ref.title
        new, ok = QInputDialog.getText(self, "名前変更", "新しい名前:", text=current)
        if not ok or not new.strip():
            return
        if kind == "folder":
            ref.name = new.strip()
        else:
            ref.title = new.strip()
            if ref is self._current_entry:
                self._loading = True
                self.title_edit.setText(ref.title)
                self._loading = False
        item.setText(0, new.strip())
        self._save_vault()

    def _on_tree_context_menu(self, pos) -> None:
        item = self.tree.itemAt(pos)
        if item is not None:
            self.tree.setCurrentItem(item)
        menu = QMenu(self)
        menu.addAction(self.act_new_folder)
        menu.addAction(self.act_new_entry)
        menu.addSeparator()
        menu.addAction(self.act_rename)
        menu.addAction(self.act_delete)
        menu.exec(self.tree.viewport().mapToGlobal(pos))

    # ---------- Password helpers ----------
    def _on_toggle_password(self, checked: bool) -> None:
        # Sync action and button states
        self.act_toggle_pw.blockSignals(True)
        self.btn_toggle_pw.blockSignals(True)
        self.act_toggle_pw.setChecked(checked)
        self.btn_toggle_pw.setChecked(checked)
        self.act_toggle_pw.blockSignals(False)
        self.btn_toggle_pw.blockSignals(False)
        if checked:
            self.password_edit.setEchoMode(QLineEdit.Normal)
            self.btn_toggle_pw.setText("隠す")
        else:
            self.password_edit.setEchoMode(QLineEdit.Password)
            self.btn_toggle_pw.setText("表示")

    def _on_copy_password(self) -> None:
        text = self.password_edit.text()
        if not text:
            return
        QGuiApplication.clipboard().setText(text)
        self._flash_status("パスワードをクリップボードにコピーしました")

    def _on_copy_account(self) -> None:
        text = self.account_edit.text()
        if not text:
            return
        QGuiApplication.clipboard().setText(text)
        self._flash_status("アカウントIDをクリップボードにコピーしました")

    def _on_generate_password(self) -> None:
        if self._current_entry is None:
            return
        pw = _generate_password()
        self.password_edit.setText(pw)
        self._on_field_changed()
        self._flash_status("パスワードを生成しました")

    def _on_open_url(self) -> None:
        url = self.url_edit.text().strip()
        if not url:
            return
        if "://" not in url:
            url = "https://" + url
        webbrowser.open(url)
        self._flash_status(f"URLを開きました: {url}")

    def _flash_status(self, message: str) -> None:
        self.lbl_message.setText(message)

    # ---------- About ----------
    def _on_about(self) -> None:
        QMessageBox.about(
            self,
            "バージョン情報",
            "<b>CyberVault</b><br>"
            "ローカル暗号化パスワード管理ツール (macOS)<br><br>"
            "AES-GCM + PBKDF2-HMAC-SHA256<br>"
            "PySide6 で実装",
        )

    # ---------- Search ----------
    def _on_search(self, text: str) -> None:
        query = text.strip().lower()

        def filter_item(item: QTreeWidgetItem) -> bool:
            has_visible_child = False
            for i in range(item.childCount()):
                if filter_item(item.child(i)):
                    has_visible_child = True
            if not query:
                item.setHidden(False)
                return True
            kind = item.data(0, ROLE_KIND)
            ref = item.data(0, ROLE_REF)
            matched = False
            if kind == "entry" and ref is not None:
                hay = " ".join([ref.title, ref.account, ref.url]).lower()
                matched = query in hay
            visible = matched or has_visible_child
            item.setHidden(not visible)
            if visible and kind == "folder":
                item.setExpanded(True)
            return visible

        for i in range(self.tree.topLevelItemCount()):
            filter_item(self.tree.topLevelItem(i))

    # ---------- Save ----------
    def _save_vault(self) -> None:
        try:
            self.vault.save()
        except Exception as exc:
            QMessageBox.critical(self, "CyberVault", f"保存に失敗しました:\n{exc}")
            return
        self._flash_status("保存しました")
        self._update_action_state()

    def closeEvent(self, event) -> None:
        try:
            self.vault.save()
        finally:
            super().closeEvent(event)
