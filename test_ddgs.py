from ddgs import DDGS
ddgs = DDGS()
try:
    results = ddgs.text("Distributed Systems & GenAI architect jobs", max_results=5, backend="google")
    print(results)
except Exception as e:
    print(f"Error: {e}")
