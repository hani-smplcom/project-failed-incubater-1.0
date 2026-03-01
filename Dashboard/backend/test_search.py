try:
    from tools.browser import search_web
    print("Testing search_web...")
    results = search_web("latest AI news")
    print(f"Results: {results[:200]}...")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
