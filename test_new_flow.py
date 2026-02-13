import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from orchestrator import Orchestrator


def test_new_flow():
    topic = "2026年のAIエージェント"
    target = "AIエンジニア"

    # Use a test vault path
    test_vault = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vault_test")
    orchestrator = Orchestrator(vault_path=test_vault)

    print("--- Testing Deep Research + Distillation + Obsidian Save ---")
    research_result = orchestrator.run_deep_research(topic)

    if not research_result or not research_result.get("raw_report"):
        print("Error: Research report is empty.")
        return

    if not research_result.get("distilled"):
        print("Warning: Distilled data is empty, using raw report.")
        research_result["distilled"] = research_result["raw_report"]

    print(f"\nKeywords extracted: {research_result.get('keywords', [])}")
    print(f"Notes saved: {len(research_result.get('note_paths', []))}")

    print("\n--- Testing Writing Phase (Progressive Disclosure + Obsidian) ---")
    final_article = orchestrator.run_writing_phase(topic, target, research_result)

    if final_article:
        # Check for wiki-links in output
        link_count = final_article.count("[[")
        print(f"\nTest Finished Successfully.")
        print(f"  Wiki-links found in article: {link_count}")
        print(f"  Article length: {len(final_article)} chars")

        # List vault files
        print(f"\n  Vault files:")
        for root, dirs, files in os.walk(test_vault):
            for f in files:
                if f.endswith(".md"):
                    rel = os.path.relpath(os.path.join(root, f), test_vault)
                    print(f"    - {rel}")
    else:
        print("\nTest Failed.")


if __name__ == "__main__":
    test_new_flow()
