import os
import re
from datetime import datetime


class ObsidianWriter:
    """
    Obsidian Vault にMarkdownノートを書き出すユーティリティ。
    YAML frontmatter付き、wiki-link対応。
    """

    # Vault内のサブフォルダ定義
    FOLDERS = {
        "knowledge": "00_Research/Knowledge",
        "history": "00_Research/History",
        "impact": "00_Research/Impact",
        "environment": "00_Research/Environment",
        "distilled": "01_Distilled",
        "article": "02_Articles",
        "keyword": "03_Keywords",
    }

    def __init__(self, vault_path: str):
        """
        Args:
            vault_path: Obsidian Vault のルートパス
        """
        self.vault_path = os.path.abspath(vault_path)
        self._ensure_folders()

    def _ensure_folders(self):
        """Vault内のサブフォルダを作成する。"""
        for folder in self.FOLDERS.values():
            path = os.path.join(self.vault_path, folder)
            os.makedirs(path, exist_ok=True)

    def _safe_filename(self, name: str) -> str:
        """ファイル名に使えない文字を除去する（日本語対応）。"""
        # ファイルシステムで使えない文字を除去
        safe = re.sub(r'[\\/:*?"<>|]', '', name)
        # 前後の空白を除去、長すぎる場合はカット
        safe = safe.strip()[:80]
        return safe

    def _build_frontmatter(self, metadata: dict) -> str:
        """YAML frontmatter を生成する。"""
        lines = ["---"]
        for key, value in metadata.items():
            if isinstance(value, list):
                lines.append(f"{key}:")
                for item in value:
                    lines.append(f"  - {item}")
            elif isinstance(value, datetime):
                lines.append(f"{key}: {value.strftime('%Y-%m-%d %H:%M')}")
            else:
                lines.append(f"{key}: {value}")
        lines.append("---")
        return "\n".join(lines)

    def inject_wikilinks(self, content: str, keywords: list) -> str:
        """
        本文中のキーワードを [[内部リンク]] に変換する。
        既に [[]] 内にあるキーワードは重複変換しない。
        """
        for keyword in keywords:
            if not keyword:
                continue
            # 既に [[keyword]] になっている場合はスキップ
            already_linked = f"[[{keyword}]]"
            if already_linked in content:
                continue
            # キーワードの最初の出現のみをリンクに変換（過剰リンクを防ぐ）
            # ただし [[...]] 内にあるものは変換しない
            pattern = re.compile(
                r'(?<!\[\[)' + re.escape(keyword) + r'(?!\]\])',
                re.IGNORECASE
            )
            content = pattern.sub(f'[[{keyword}]]', content, count=1)
        return content

    def save_note(
        self,
        content: str,
        note_type: str,
        title: str,
        topic: str,
        keywords: list = None,
        tags: list = None,
        extra_metadata: dict = None,
        background: str = None,
        outlook: str = None,
    ) -> str:
        """
        Obsidianノートとして保存する。

        Args:
            content: ノート本文（Markdown）
            note_type: ノートの種類（FOLDERS のキー: knowledge, history, etc.）
            title: ノートのタイトル
            topic: 元のテーマ
            keywords: [[内部リンク]] に変換するキーワードリスト
            tags: YAML frontmatterに付与するタグ
            extra_metadata: 追加のメタデータ
            background: 背景（この情報はどこから来たか）
            outlook: 展望（次にどんな問いに繋がるか）

        Returns:
            保存先のファイルパス
        """
        folder = self.FOLDERS.get(note_type, "02_Articles")
        safe_title = self._safe_filename(title)
        filename = f"{safe_title}.md"
        filepath = os.path.join(self.vault_path, folder, filename)

        # メタデータ構築
        metadata = {
            "title": title,
            "topic": topic,
            "type": note_type,
            "date": datetime.now(),
            "tags": tags or [note_type, topic],
        }

        # キーワードがあれば linked_topics に追加
        if keywords:
            metadata["linked_topics"] = keywords

        # 背景・展望をメタデータに追加
        if background:
            metadata["background"] = background
        if outlook:
            metadata["outlook"] = outlook

        # 追加メタデータをマージ
        if extra_metadata:
            metadata.update(extra_metadata)

        # frontmatter生成
        frontmatter = self._build_frontmatter(metadata)

        # キーワードによる内部リンク変換
        if keywords:
            content = self.inject_wikilinks(content, keywords)

        # 背景・展望セクションを本文末尾に追加
        context_section = ""
        if background or outlook:
            context_section = "\n\n---\n\n## 文脈情報\n"
            if background:
                context_section += f"\n### 背景（この情報はどこから来たか）\n{background}\n"
            if outlook:
                context_section += f"\n### 展望（次にどんな問いに繋がるか）\n{outlook}\n"

        # ファイル書き出し
        full_content = f"{frontmatter}\n\n# {title}\n\n{content}{context_section}\n"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(full_content)

        print(f"  📝 Saved: {filepath}")
        return filepath

    def save_keyword_moc(self, topic: str, keywords: list, note_paths: list) -> str:
        """
        キーワードMOC（Map of Content）ノートを生成・保存する。

        Args:
            topic: メインテーマ
            keywords: キーワードリスト
            note_paths: 関連ノートのパスリスト

        Returns:
            MOCファイルのパス
        """
        safe_topic = self._safe_filename(topic)
        filename = f"MOC_{safe_topic}.md"
        filepath = os.path.join(self.vault_path, self.FOLDERS["keyword"], filename)

        metadata = {
            "title": f"MOC: {topic}",
            "type": "moc",
            "date": datetime.now(),
            "tags": ["MOC", topic],
        }
        frontmatter = self._build_frontmatter(metadata)

        # キーワード一覧
        kw_section = "## キーワード\n\n"
        for kw in keywords:
            kw_section += f"- [[{kw}]]\n"

        # 関連ノート一覧
        notes_section = "\n## 関連ノート\n\n"
        for path in note_paths:
            note_name = os.path.splitext(os.path.basename(path))[0]
            notes_section += f"- [[{note_name}]]\n"

        full_content = f"{frontmatter}\n\n# MOC: {topic}\n\n{kw_section}{notes_section}\n"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(full_content)

        print(f"  🗺️  Saved MOC: {filepath}")
        return filepath

    def list_existing_notes(self) -> list:
        """Vault内の既存ノート名を一覧取得する（リンクマッチング用）。"""
        notes = []
        for root, dirs, files in os.walk(self.vault_path):
            for f in files:
                if f.endswith(".md"):
                    notes.append(os.path.splitext(f)[0])
        return notes
