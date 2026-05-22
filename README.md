# CyberVault

クラシックなWindows製パスワード管理ソフト（ID Manager 等）の操作感を意識した、macOS 向けのローカル暗号化パスワードマネージャー。PySide6（Qt for Python）で実装。

- 2ペイン構成: 左にフォルダ／項目ツリー、右に詳細フォーム
- マスターパスワードで AES-GCM 暗号化したローカルファイルに保存（外部送信なし）
- パスワード生成・コピー・URL を開く・検索
- macOS .app バンドルとして配布可能

> **位置付け**: 個人用途・学習目的のクリーンルーム実装です。ID Manager の UI／挙動を参考にしていますが、コード・アイコン・名称はすべて独自のものです。

## スクリーンショット

> ※ 初回リリース時点ではスクリーンショット未追加。`screenshots/` に追加予定。

## 機能

| 機能 | 説明 |
| --- | --- |
| マスターパスワード | 起動時に入力。PBKDF2-HMAC-SHA256（480,000 iterations）で鍵導出 |
| 暗号化 | AES-256-GCM。salt + nonce + 認証タグ付き |
| ツリー | フォルダの入れ子可。右クリックメニューで CRUD |
| 項目編集 | タイトル / アカウントID / パスワード / URL / メモ |
| パスワード生成 | 16桁・記号入り。`secrets` モジュール使用 |
| クリップボードコピー | アカウントID / パスワードをワンクリックで |
| URL を開く | デフォルトブラウザで開く |
| 検索 | タイトル・ID・URL で絞り込み（フォルダは自動展開） |
| 自動保存 | 編集／削除／追加のたびに保存。終了時にも保存 |

## セキュリティモデル

- ボルトファイル: `~/Library/Application Support/CyberVault/vault.cv`
- ファイル形式:
  ```
  | "CVLT" | version(1byte) | iterations(4byte BE) | salt(16) | nonce(12) | ciphertext+tag(...) |
  ```
- 鍵導出: PBKDF2-HMAC-SHA256, 480,000 iterations（OWASP 2023 推奨）
- 暗号化: AES-256-GCM（認証付き暗号、改竄検出あり）
- マスターパスワードはメモリ上のみ。ファイル・キーチェーンには保存されない

### 既知の限界

- 自動ロック（一定時間無操作）未実装
- クリップボード自動クリア未実装
- セキュリティ監査未実施 — **重要度の高いパスワードを保存する用途には推奨しません**

## インストール

### 1. ビルド済み `.dmg` を使う（推奨）

[Releases](https://github.com/wasaosamu/CyberVault/releases) から `CyberVault.dmg` をダウンロードし、開いて `Applications` フォルダにドラッグ。

> **初回起動時の注意**: 署名・公証していないため macOS Gatekeeper にブロックされます。
> 1. `CyberVault.app` を右クリック → **開く**
> 2. 警告ダイアログで「開く」をクリック
> 3. 2回目以降は通常どおりダブルクリック可能

### 2. ソースから動かす

```bash
git clone https://github.com/wasaosamu/CyberVault.git
cd CyberVault
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m src
```

要件: Python 3.10+ （3.14 で動作確認済み）、macOS 11+

## ビルド方法

`.app` バンドルと `.dmg` を再生成する手順:

```bash
# 1. PyInstaller と Pillow を入れる
.venv/bin/pip install pyinstaller pillow

# 2. アイコン生成（.iconset → .icns）
.venv/bin/python packaging/generate_icon.py

# 3. .app をビルド
.venv/bin/pyinstaller --noconfirm --clean CyberVault.spec
# → dist/CyberVault.app

# 4. .dmg を作成
./packaging/make_dmg.sh
# → dist/CyberVault.dmg
```

ビルドサイズの目安: `.app` 約 113 MB、`.dmg` 約 49 MB（PySide6 + Qt ランタイム同梱）

## プロジェクト構成

```
.
├── src/
│   ├── __main__.py        # エントリポイント（パレット・QSS適用）
│   ├── crypto.py          # AES-GCM + PBKDF2
│   ├── vault.py           # データモデル + 暗号化保存
│   ├── login_dialog.py    # マスターパスワード入力
│   ├── main_window.py     # メインウィンドウ（2ペイン UI）
│   └── style.py           # クラシックWin32風 QSS
├── packaging/
│   ├── generate_icon.py   # .icns 生成スクリプト
│   ├── make_dmg.sh        # .dmg ビルドスクリプト
│   └── CyberVault.icns
├── CyberVault.spec        # PyInstaller spec
├── run.py                 # PyInstaller 用エントリ
├── requirements.txt
└── README.md
```

## 技術スタック

- [PySide6](https://doc.qt.io/qtforpython-6/) — Qt for Python (LGPL)
- [cryptography](https://cryptography.io/) — AES-GCM / PBKDF2
- [Pillow](https://pillow.readthedocs.io/) — アイコン生成（ビルド時のみ）
- [PyInstaller](https://pyinstaller.org/) — .app バンドル化

## ライセンス

未定（個人プロジェクト）。利用したい場合は Issue でご相談ください。
