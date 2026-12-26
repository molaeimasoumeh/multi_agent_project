from agent.knowledge.catalog_loader import load_knowledge_base

loader = load_knowledge_base()

print("Knowledge files loaded successfully:\n")

for key, content in loader.get_all().items():

    print(f"{key}:")
    print(f"Top-level keys: {list(content.keys())}")
    print("-" * 50)