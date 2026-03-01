
import sys
import os
import asyncio
import time

# Add path for import
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

async def test_brain():
    print("--- [HEALTH CHECK] Starting System Verification ---")
    start_time = time.time()
    
    try:
        from jarvis import brain
        print("[PASS] jarvis.py imported successfully.")
        
        # Test 1: Brain Identification
        agents = brain.list_active_agents()
        print(f"[INFO] Active Agents:\n{agents}")
        if "Unified Brain" in agents:
            print("[PASS] Unified Brain Identity Verified.")
        else:
            print("[FAIL] Brain Identity Mismatch.")

        # Test 2: Connection & Streaming
        print("\n--- Testing Oracle Connection (Gemini 2.0 Streaming) ---")
        
        c = 0
        response_text = ""
        async for chunk in brain.stream_chat("Hello, are you online? Reply with 'SYSTEM_ONLINE'."):
            c += 1
            if chunk:
                response_text += chunk
                sys.stdout.write(".")
                sys.stdout.flush()
        
        print(f"\n[INFO] Response received: {response_text.strip()}")
        
        if "SYSTEM_ONLINE" in response_text:
            print("[PASS] Oracle Connection Confirmed.")
        else:
            print("[WARN] unexpected response content, but connection works.")
            
        params = f"Chunks: {c} | Latency: {time.time() - start_time:.2f}s"
        print(f"[PASS] Performance: {params}")

    except Exception as e:
        print(f"\n[CRITICAL FAIL] Exception during verification: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_brain())
