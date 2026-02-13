from utils.llm import call_gemini
from utils.reference_loader import load_references
from prompts.system_prompts import CRITIC_PROMPT, RERANKER_PROMPT


class CriticAgent:
    def __init__(self):
        self.system_prompt = CRITIC_PROMPT

    def run(self, research_data: str, draft_text: str = None, keywords: list = None) -> str:
        """
        Critiques the provided research data or draft text.
        Loads review references and Obsidian guidelines for systematic review.

        Args:
            research_data: Research report text
            draft_text: Draft article text
            keywords: Keywords list for maintaining [[wiki-links]]
        """
        # Phase: Load review references (Progressive Disclosure)
        print("  > [Critic] Loading review references...")
        review_refs = load_references("review", [
            "logic-check-criteria.md",
            "fact-check-checklist.md"
        ])

        # Load Obsidian output guidelines
        obsidian_refs = load_references("obsidian", [
            "obsidian-output-guidelines.md"
        ])

        content_to_review = ""
        if research_data:
            content_to_review += f"## リサーチ結果\n{research_data}\n\n"
        if draft_text:
            content_to_review += f"## 草稿\n{draft_text}\n\n"

        # キーワードリストがあれば提供
        keyword_instruction = ""
        if keywords:
            kw_list = ", ".join([f"[[{kw}]]" for kw in keywords[:15]])
            keyword_instruction = f"""
## 維持すべき内部リンク
以下のキーワードが [[]] で囲まれている場合、それを維持してください：
{kw_list}
"""

        user_prompt = f"""以下の内容に対して、読者の視点から厳しく批判し、論理的欠陥や不足情報を指摘してください。

## 参照資料（レビュー基準）
以下の基準に基づいて体系的にレビューしてください：

{review_refs}

## Obsidian出力基準
{obsidian_refs}
{keyword_instruction}

## レビュー対象
{content_to_review}"""

        print(f"--- [Critic] Reviewing content with reference-based criteria ---")
        response = call_gemini(user_prompt, system_instruction=self.system_prompt)
        return response

    def rerank_info(self, research_data: str, topic: str, target: str) -> str:
        """
        リランカー（再評価）として機能する。
        リサーチで収集された情報を、記事の目的にとって本当に重要な順に並べ替える。

        Args:
            research_data: リサーチ結果のテキスト
            topic: 記事のテーマ
            target: ターゲット読者

        Returns:
            重要度順に並べ替えられた情報テキスト
        """
        print(f"  > [Critic/Reranker] Re-ranking information for: {topic}")

        user_prompt = f"""以下のリサーチ結果を、記事の目的にとって本当に重要な順に並べ替えてください。

## 記事のテーマ
{topic}

## ターゲット読者
{target}

## リサーチ結果（並べ替え対象）
{research_data}

## 指示
- 上位10〜15項目に絞ること。
- 各項目に重要度（★1〜5）と理由を付記すること。
- 除外した情報には除外理由を記載すること。
- 主張の方向性（肯定/否定）を明確にラベリングすること。
"""

        print(f"--- [Critic/Reranker] Re-ranking with importance scoring ---")
        response = call_gemini(user_prompt, system_instruction=RERANKER_PROMPT)
        return response
