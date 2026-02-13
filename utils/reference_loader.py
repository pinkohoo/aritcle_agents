import os

# Base directory for references (relative to the agent project root)
REFERENCES_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references")


def load_reference(category: str, filename: str) -> str:
    """
    Load a single reference file by category and filename.
    
    Args:
        category: The reference category (e.g., 'writing', 'review', 'proofreading')
        filename: The filename within the category directory
    
    Returns:
        The content of the reference file, or empty string if not found.
    """
    filepath = os.path.join(REFERENCES_DIR, category, filename)
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print(f"  [Reference Loader] Warning: Reference file not found: {filepath}")
        return ""
    except Exception as e:
        print(f"  [Reference Loader] Error reading {filepath}: {e}")
        return ""


def load_references(category: str, filenames: list) -> str:
    """
    Load multiple reference files from a category and concatenate them.
    
    Args:
        category: The reference category
        filenames: List of filenames to load
    
    Returns:
        Concatenated content of all reference files, separated by section dividers.
    """
    contents = []
    for filename in filenames:
        content = load_reference(category, filename)
        if content:
            contents.append(content)
    
    return "\n\n---\n\n".join(contents)


def list_references(category: str = None) -> list:
    """
    List available reference files, optionally filtered by category.
    
    Args:
        category: Optional category to filter by
    
    Returns:
        List of (category, filename) tuples.
    """
    results = []
    if category:
        cat_dir = os.path.join(REFERENCES_DIR, category)
        if os.path.isdir(cat_dir):
            for f in os.listdir(cat_dir):
                if f.endswith(".md"):
                    results.append((category, f))
    else:
        if os.path.isdir(REFERENCES_DIR):
            for cat in os.listdir(REFERENCES_DIR):
                cat_dir = os.path.join(REFERENCES_DIR, cat)
                if os.path.isdir(cat_dir):
                    for f in os.listdir(cat_dir):
                        if f.endswith(".md"):
                            results.append((cat, f))
    return results
