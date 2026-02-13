from utils.llm import call_gemini
from utils.reference_loader import load_references
from utils.keyword_extractor import extract_keywords
from prompts.system_prompts import (
    RESEARCHER_PROMPT,
    RESEARCH_KNOWLEDGE_PROMPT,
    RESEARCH_HISTORY_PROMPT,
    RESEARCH_IMPACT_PROMPT,
    RESEARCH_ENVIRONMENT_PROMPT,
    RESEARCH_SYNTHESIS_PROMPT,
    RESEARCH_DISTILL_PROMPT
)


class ResearchAgent:
    def __init__(self):
        self.system_prompt = RESEARCHER_PROMPT

    def run_deep_research(self, topic: str, obsidian_writer=None) -> dict:
        """
        Conducts deep research on the given topic from 4 perspectives.
        Each perspective is saved as an individual Obsidian note.

        Args:
            topic: Research topic
            obsidian_writer: Optional ObsidianWriter instance for saving notes

        Returns:
            dict with:
                - raw_report: synthesized full report
                - distilled: structured key facts
                - perspectives: dict of individual perspective outputs
                - keywords: extracted keywords list
                - note_paths: list of saved note file paths
        """
        print(f"--- [Researcher] Starting Deep Research for: {topic} ---")

        perspectives = {}
        note_paths = []

        # 1. Knowledge
        print("  > Researching Knowledge & Definition...")
        knowledge = call_gemini(topic, system_instruction=RESEARCH_KNOWLEDGE_PROMPT)
        perspectives["knowledge"] = knowledge

        # 2. History
        print("  > Researching History & Background...")
        history = call_gemini(topic, system_instruction=RESEARCH_HISTORY_PROMPT)
        perspectives["history"] = history

        # 3. Impact
        print("  > Researching Impact & Benefits...")
        impact = call_gemini(topic, system_instruction=RESEARCH_IMPACT_PROMPT)
        perspectives["impact"] = impact

        # 4. Environment
        print("  > Researching Environment & Outlook...")
        environment = call_gemini(topic, system_instruction=RESEARCH_ENVIRONMENT_PROMPT)
        perspectives["environment"] = environment

        # 5. Extract keywords from all research data
        all_research_text = f"{knowledge}\n{history}\n{impact}\n{environment}"
        keywords = extract_keywords(all_research_text, topic)

        # 6. Save individual research notes to Obsidian
        if obsidian_writer:
            perspective_labels = {
                "knowledge": "知識・定義",
                "history": "歴史・背景",
                "impact": "恩恵・影響",
                "environment": "環境・展望",
            }
            for key, label in perspective_labels.items():
                title = f"{topic}_{label}"
                path = obsidian_writer.save_note(
                    content=perspectives[key],
                    note_type=key,
                    title=title,
                    topic=topic,
                    keywords=keywords,
                    tags=[key, "research", topic],
                )
                note_paths.append(path)

        # 7. Synthesis
        print("  > Synthesizing Research Report...")
        raw_data = f"""
## 1. 知識・定義
{knowledge}

## 2. 歴史・背景
{history}

## 3. 恩恵・影響
{impact}

## 4. 環境・展望
{environment}
"""
        report = call_gemini(raw_data, system_instruction=RESEARCH_SYNTHESIS_PROMPT)

        # 8. Distill (raw research → structured references)
        print("  > Distilling research into structured references...")
        distilled = call_gemini(raw_data, system_instruction=RESEARCH_DISTILL_PROMPT)

        # 9. Save distilled note to Obsidian
        if obsidian_writer:
            path = obsidian_writer.save_note(
                content=distilled,
                note_type="distilled",
                title=f"{topic}_蒸留レポート",
                topic=topic,
                keywords=keywords,
                tags=["distilled", "research", topic],
            )
            note_paths.append(path)

        return {
            "raw_report": report,
            "distilled": distilled,
            "perspectives": perspectives,
            "keywords": keywords,
            "note_paths": note_paths,
        }

    def run(self, topic: str, obsidian_writer=None) -> dict:
        return self.run_deep_research(topic, obsidian_writer)
