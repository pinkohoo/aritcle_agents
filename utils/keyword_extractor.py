from utils.llm import call_gemini

KEYWORD_EXTRACTION_PROMPT = """
あなたはテキストからキーワードを抽出する専門エージェントです。
以下のテキストから、Obsidianのナレッジグラフで他のノートと接続するための重要なキーワードを抽出してください。

## ルール
1. **抽出数**: 5〜15個のキーワードを抽出すること
2. **粒度**: 1語〜3語の名詞句にすること（「AIエージェント」「機械学習」「自然言語処理」など）
3. **汎用性**: 他のトピックのノートとも繋がりやすい、適度に抽象的なキーワードを含めること
4. **具体性**: テーマ固有の重要キーワードも含めること
5. **日本語優先**: 日本語のキーワードを優先すること（必要に応じて英語も可）

## 出力形式
キーワードを1行1つで出力してください。余分な説明や番号付けは不要です。

例:
AI
機械学習
自然言語処理
ニューラルネットワーク
深層学習
"""


def extract_keywords(text: str, topic: str = "") -> list:
    """
    テキストからObsidian内部リンク用のキーワードを抽出する。

    Args:
        text: キーワードを抽出するテキスト
        topic: テーマ（追加コンテキストとして使用）

    Returns:
        キーワードのリスト
    """
    prompt = f"テーマ: {topic}\n\n以下のテキストからキーワードを抽出してください:\n\n{text[:3000]}"

    print("  🔑 Extracting keywords for Obsidian links...")
    result = call_gemini(prompt, system_instruction=KEYWORD_EXTRACTION_PROMPT)

    # 結果をパースしてリストに変換
    keywords = []
    for line in result.strip().split("\n"):
        keyword = line.strip().lstrip("- ").lstrip("・").strip()
        # 空行、番号付き行のクリーンアップ
        keyword = keyword.lstrip("0123456789.）) ").strip()
        if keyword and len(keyword) <= 30:  # 長すぎるものは除外
            keywords.append(keyword)

    # テーマ自体もキーワードに含める
    if topic and topic not in keywords:
        keywords.insert(0, topic)

    print(f"  🔑 Extracted {len(keywords)} keywords: {keywords[:5]}...")
    return keywords


def match_existing_notes(keywords: list, existing_notes: list) -> list:
    """
    抽出したキーワードとVault内の既存ノート名をマッチングする。

    Args:
        keywords: 抽出されたキーワードリスト
        existing_notes: Vault内の既存ノート名リスト

    Returns:
        既存ノートとマッチしたキーワードリスト（優先的にリンク化すべき）
    """
    matched = []
    for kw in keywords:
        for note in existing_notes:
            if kw.lower() in note.lower() or note.lower() in kw.lower():
                matched.append(kw)
                break
    return matched
