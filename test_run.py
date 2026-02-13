import sys
import os

# Add parent dir
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from orchestrator import Orchestrator

def test():
    print("Testing Workflow (Progressive Disclosure)...")
    orchestrator = Orchestrator()
    topic = "2026年のWebライター生存戦略"
    target = "AIに仕事を奪われないか不安なWebライター"
    
    final_article = orchestrator.run_flow(topic, target)
    print("\nTest Finished.")
    print("Final Article Length:", len(final_article))

if __name__ == "__main__":
    test()
