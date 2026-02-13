import os
import sys

# Add the parent directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from orchestrator import Orchestrator


def main():
    print("=" * 60)
    print("  🖊️  AI Writing Agent Team — Obsidian Integration")
    print("  📁 Outputs are saved to Obsidian Vault with [[wiki-links]]")
    print("=" * 60)

    # Vault path configuration
    default_vault = r"C:\Users\USER234\obsidian\obsidian"
    vault_input = input(f"\nVault path (Enter for default: {default_vault}): ").strip()
    vault_path = vault_input if vault_input else default_vault

    topic = input("\nEnter the article topic (テーマを入力): ")
    if not topic:
        print("Topic is required.")
        return

    orchestrator = Orchestrator(vault_path=vault_path)

    # ──────────────────────────────────────────────
    # Phase 1: Deep Research + Distillation
    # ──────────────────────────────────────────────
    print("\n" + "─" * 60)
    print("🌱 PHASE 1: DEEP RESEARCH & DISTILLATION")
    print("   4つのフィルター（知識・歴史・恩恵・環境）で情報を収集")
    print("   → 個別リサーチノートとしてVaultに保存")
    print("─" * 60 + "\n")

    research_result = orchestrator.run_deep_research(topic)

    print("\n" + "=" * 50)
    print("📊 RESEARCH REPORT (Synthesized)")
    print("=" * 50)
    print(research_result["raw_report"][:500], "...\n")

    print("=" * 50)
    print("🧪 DISTILLED KEY FACTS")
    print("=" * 50)
    print(research_result["distilled"][:500], "...\n")

    print("=" * 50)
    print(f"🔑 KEYWORDS: {research_result['keywords']}")
    print("=" * 50 + "\n")

    # ──────────────────────────────────────────────
    # Phase 2: Target Selection
    # ──────────────────────────────────────────────
    print("─" * 60)
    print("🎯 PHASE 2: TARGET SELECTION")
    print("─" * 60)
    print("Based on the research above, please define the target audience.")
    target = input("Enter the target audience (ターゲット読者を入力): ")
    if not target:
        target = "一般読者"

    # ──────────────────────────────────────────────
    # Phase 3: Writing (Progressive Disclosure + Obsidian)
    # ──────────────────────────────────────────────
    print("\n" + "─" * 60)
    print("🧶 PHASE 3: WRITING (Progressive Disclosure + Obsidian)")
    print("   Phase 3-1: Draft     → writing refs + Obsidian guidelines")
    print("   Phase 3-2: Critique  → review refs + wiki-link maintenance")
    print("   Phase 3-3: Refine    → writing refs + wiki-link maintenance")
    print("   Phase 3-4: Proofread → proofreading refs + Obsidian output")
    print("   Phase 3-5: Save      → Vault保存 + MOC生成")
    print("─" * 60 + "\n")

    orchestrator.run_writing_phase(topic, target, research_result)

    # ──────────────────────────────────────────────
    # Final Summary
    # ──────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("✅ COMPLETE!")
    print("=" * 60)
    print(f"\n📁 Vault location: {vault_path}")
    print("   Open this folder in Obsidian to see the graph view.\n")

    # List saved files
    print("📄 Saved files:")
    for root, dirs, files in os.walk(vault_path):
        for f in files:
            if f.endswith(".md"):
                rel = os.path.relpath(os.path.join(root, f), vault_path)
                print(f"   - {rel}")


if __name__ == "__main__":
    main()
