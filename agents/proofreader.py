from utils.llm import call_gemini
from utils.reference_loader import load_references
from prompts.system_prompts import PROOFREADER_PROMPT


class ProofreaderAgent:
    def __init__(self):
        self.system_prompt = PROOFREADER_PROMPT

    def run(self, draft_text: str, target_persona: str = "一般的な読者", keywords: list = None) -> str:
        """
        Proofreads and polishes the draft text.
        Loads proofreading references and Obsidian guidelines.
        Ensures [[wiki-links]] are maintained in the final output.

        Args:
            draft_text: Draft article text to proofread
            target_persona: Target audience description
            keywords: Keywords list for maintaining [[wiki-links]]
        """
        # Phase: Load proofreading references (Progressive Disclosure)
        print("  > [Proofreader] Loading proofreading references...")
        proofreading_refs = load_references("proofreading", [
            "compliance-checklist.md",
            "naturalness-checklist.md"
        ])

        # Load Obsidian output guidelines
        obsidian_refs = load_references("obsidian", [
            "obsidian-output-guidelines.md"
        ])

        # キーワードリストがあれば提供
        keyword_instruction = ""
        if keywords:
            kw_list = ", ".join([f"[[{kw}]]" for kw in keywords[:15]])
            keyword_instruction = f"""
## 維持すべき内部リンク
以下のキーワードの [[]] リンクは削除せず、完成稿でも維持してください：
{kw_list}
"""

        user_prompt = f"""以下の草稿を校閲し、完成稿を作成してください。
ターゲット読者: {target_persona}

## 参照資料（校閲基準）
以下のチェックリストに基づいて体系的に校閲してください：

{proofreading_refs}

## Obsidian出力基準
完成稿は Obsidian ノートとしてそのまま使える Markdown 形式にしてください：

{obsidian_refs}
{keyword_instruction}

## 草稿
{draft_text}"""

        print(f"--- [Proofreader] Polishing text with reference-based criteria ---")
        response = call_gemini(user_prompt, system_instruction=self.system_prompt)
        return response
