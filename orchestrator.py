import os
from agents.researcher import ResearchAgent
from agents.critic import CriticAgent
from agents.proofreader import ProofreaderAgent
from utils.llm import call_gemini
from utils.reference_loader import load_references
from utils.obsidian_writer import ObsidianWriter
from utils.keyword_extractor import extract_keywords
from prompts.system_prompts import ORCHESTRATOR_PROMPT, SCORING_PROMPT


class Orchestrator:
    def __init__(self, vault_path: str = None):
        """
        Args:
            vault_path: Obsidian Vault のパス（デフォルト: ./vault/）
        """
        self.researcher = ResearchAgent()
        self.critic = CriticAgent()
        self.proofreader = ProofreaderAgent()
        self.system_prompt = ORCHESTRATOR_PROMPT

        # Vault パスの設定
        if vault_path is None:
            vault_path = r"C:\Users\USER234\obsidian\obsidian"
        self.obsidian = ObsidianWriter(vault_path)

    def write_draft(self, topic: str, target: str, research_data: str, keywords: list = None) -> str:
        """
        Writes an initial draft based on the topic, target, and research data.
        Loads writing references + Obsidian guidelines (Progressive Disclosure).
        """
        # Load writing references
        print("  > [Orchestrator] Loading writing references...")
        writing_refs = load_references("writing", [
            "article-structure-guidelines.md",
            "tone-and-style-guidelines.md"
        ])

        # Load Obsidian output guidelines
        obsidian_refs = load_references("obsidian", [
            "obsidian-output-guidelines.md"
        ])

        # キーワード指示
        keyword_instruction = ""
        if keywords:
            kw_list = ", ".join([f"[[{kw}]]" for kw in keywords[:15]])
            keyword_instruction = f"""
## 使用すべき内部リンク
以下のキーワードを本文中で最初に登場する箇所で [[]] で囲んでください：
{kw_list}
"""

        prompt = f"""
あなたはライターです。以下の情報と参照資料を元に、記事の初稿を執筆してください。

## テーマ
{topic}

## ターゲット読者
{target}

## リサーチ結果（重要事実）
{research_data}

## 参照資料（執筆基準）
以下のガイドラインに従って執筆してください：

{writing_refs}

## Obsidian出力基準
以下の基準に従い、[[内部リンク]] を含むMarkdownで出力してください：

{obsidian_refs}
{keyword_instruction}

## 指示
- 上記の記事構成ガイドラインに従って構成案を作成してから執筆すること。
- トーン＆マナーガイドラインに基づいた文体で書くこと。
- 導入、本文（見出し付き）、まとめの構成にすること。
- ターゲット読者に響く内容にすること。
- 重要な専門用語は [[キーワード]] 形式で出力すること。
"""
        print(f"--- [Orchestrator] Writing initial draft with references + Obsidian links ---")
        return call_gemini(prompt)

    def refine_draft(self, current_draft: str, critique: str, keywords: list = None) -> str:
        """
        Refines the draft based on critique.
        Re-loads writing references for consistency.
        """
        print("  > [Orchestrator] Loading writing references for refinement...")
        writing_refs = load_references("writing", [
            "article-structure-guidelines.md",
            "tone-and-style-guidelines.md"
        ])

        keyword_instruction = ""
        if keywords:
            kw_list = ", ".join([f"[[{kw}]]" for kw in keywords[:15]])
            keyword_instruction = f"""
## 維持すべき内部リンク
以下のキーワードの [[]] リンクは維持してください：
{kw_list}
"""

        prompt = f"""
以下の批判・フィードバックを元に、記事案を修正・改善してください。

## 現在の草稿
{current_draft}

## 批判・フィードバック
{critique}

## 参照資料（執筆基準）
修正時も以下のガイドラインに従ってください：

{writing_refs}
{keyword_instruction}

## 指示
- 指摘された論理的矛盾を解消すること。
- 不足している情報を補う（または「追記予定」とすること）。
- 反論に対する回答を盛り込むこと。
- [[内部リンク]] を維持すること。
"""
        print(f"--- [Orchestrator] Refining draft with references + Obsidian links ---")
        return call_gemini(prompt)

    def run_deep_research(self, topic: str) -> dict:
        """
        Runs the deep research phase.
        Saves individual research notes to the Obsidian Vault with background/outlook.
        """
        print(f"🌱 Starting Deep Research for: {topic}")
        result = self.researcher.run_deep_research(topic, obsidian_writer=self.obsidian)
        print("\n--- Deep Research Report ---\n", result["raw_report"][:200], "...\n(truncated)\n")
        print("\n--- Distilled Key Facts ---\n", result["distilled"][:200], "...\n(truncated)\n")
        print(f"\n🔑 Keywords: {result['keywords']}")
        print(f"📝 Saved {len(result['note_paths'])} notes to Vault")
        return result

    def evaluate_concepts(self, research_data: str, topic: str) -> str:
        """
        テーマ・論点を本質性・広がり・改善優先度の3軸でスコアリングする。

        Args:
            research_data: リサーチ結果のテキスト
            topic: 記事のテーマ

        Returns:
            スコアリング結果のテキスト
        """
        print(f"📊 Scoring concepts for: {topic}")

        user_prompt = f"""以下のリサーチ結果から、テーマや論点を抽出し、3軸でスコアリングしてください。

## テーマ
{topic}

## リサーチ結果
{research_data}

## 指示
- 各テーマ・論点を「本質性」「広がり」「改善優先度」の3軸で1〜10点でスコアリングしてください。
- 合計スコアが最も高いテーマを推薦し、その理由を述べてください。
- 表形式で出力してください。
"""

        scoring_result = call_gemini(user_prompt, system_instruction=SCORING_PROMPT)
        print("\n--- Scoring Result ---\n", scoring_result[:300], "...\n(truncated)\n")
        return scoring_result

    def run_writing_phase(self, topic: str, target: str, research_data: dict) -> str:
        """
        Runs the writing phase with Progressive Disclosure + Obsidian integration:
        - Phase 1 (Draft): writing refs + Obsidian guidelines + keywords
        - Phase 1.5 (Scoring): Evaluate concepts by 3-axis scoring
        - Phase 1.7 (Re-ranking): Re-rank information by importance
        - Phase 2 (Critique): review refs + keyword maintenance
        - Phase 3 (Refine): writing refs + keyword maintenance
        - Phase 4 (Proofread): proofreading refs + Obsidian output
        - Phase 5 (Save): Save to Obsidian Vault + MOC generation
        """
        # Extract data from research result
        distilled = research_data.get("distilled", "") if isinstance(research_data, dict) else research_data
        raw_report = research_data.get("raw_report", "") if isinstance(research_data, dict) else research_data
        keywords = research_data.get("keywords", []) if isinstance(research_data, dict) else []
        note_paths = research_data.get("note_paths", []) if isinstance(research_data, dict) else []

        print(f"🧶 Starting Writing Phase for: {topic}")
        print(f"   Target Persona: {target}")
        print(f"   Keywords: {keywords[:5]}...\n")

        # Phase 1.5: Scoring (概念評価)
        print("\n=== Phase 1.5: Scoring (本質性・広がり・改善優先度) ===")
        scoring_result = self.evaluate_concepts(distilled, topic)

        # Phase 1.7: Re-ranking (リランキング)
        print("\n=== Phase 1.7: Re-ranking (重要度順に並べ替え) ===")
        reranked_data = self.critic.rerank_info(distilled, topic, target)
        print("\n--- Re-ranked Data ---\n", reranked_data[:300], "...\n(truncated)\n")

        # Phase 2: Write Initial Draft (リランクされた情報を使用)
        print("\n=== Phase 2: Writing Draft (writing refs + Obsidian guidelines) ===")
        draft_input = f"""## スコアリング結果
{scoring_result}

## リランキング結果（重要度順）
{reranked_data}

## 蒸留データ
{distilled}"""
        initial_draft = self.write_draft(topic, target, draft_input, keywords)
        print("\n--- Initial Draft ---\n", initial_draft[:200], "...\n(truncated)\n")

        # Phase 3: Critique (CriticAgent loads review refs + Obsidian refs)
        print("\n=== Phase 3: Critique (review refs + Obsidian link maintenance) ===")
        critique = self.critic.run(raw_report, initial_draft, keywords)
        print("\n--- Critique ---\n", critique[:200], "...\n(truncated)\n")

        # Phase 4: Refine Draft
        print("\n=== Phase 4: Refine Draft (writing refs + keyword maintenance) ===")
        refined_draft = self.refine_draft(initial_draft, critique, keywords)
        print("\n--- Refined Draft ---\n", refined_draft[:200], "...\n(truncated)\n")

        # Phase 5: Proofread (ProofreaderAgent loads proofreading refs + Obsidian refs)
        print("\n=== Phase 5: Proofread (proofreading refs + Obsidian output) ===")
        final_article = self.proofreader.run(refined_draft, target, keywords)
        print("\n--- Final Article ---\n", final_article[:200], "...\n(truncated)\n")

        # Phase 6: Save to Obsidian Vault
        print("\n=== Phase 6: Save to Obsidian Vault ===")

        # Ensure wiki-links are injected
        final_article = self.obsidian.inject_wikilinks(final_article, keywords)

        # Save article as Obsidian note (with background/outlook)
        article_path = self.obsidian.save_note(
            content=final_article,
            note_type="article",
            title=f"{topic}",
            topic=topic,
            keywords=keywords,
            tags=["article", topic],
            background=f"テーマ '{topic}' に対する4分野リサーチ（3つのレンズ分析付き）に基づいて作成。スコアリングとリランキングを経て執筆。",
            outlook=f"この記事から派生する次の調査テーマ：スコアリング結果の上位テーマの深掘り、反論レンズから浮上した課題の追跡調査。",
        )
        note_paths.append(article_path)

        # Generate MOC (Map of Content)
        moc_path = self.obsidian.save_keyword_moc(topic, keywords, note_paths)

        # Print summary
        print(f"\n🌐 Obsidian Vault Summary:")
        print(f"   📝 Research notes: {len(note_paths) - 1}")
        print(f"   📄 Article: {article_path}")
        print(f"   🗺️  MOC: {moc_path}")
        print(f"   🔑 Keywords: {len(keywords)}")
        print(f"   📊 Scoring: completed")
        print(f"   🔄 Re-ranking: completed")

        # Also save a local copy for convenience
        filename = f"article_{topic[:10].replace(' ', '_')}.md"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(final_article)
        print(f"\n   💾 Local copy: {filename}")

        return final_article

    def run_flow(self, topic: str, target: str):
        """Legacy/Combined flow"""
        research_data = self.run_deep_research(topic)
        return self.run_writing_phase(topic, target, research_data)
