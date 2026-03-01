
import sys
import os
import time
from dotenv import load_dotenv

# Explicitly load .env
load_dotenv()

print(f"DEBUG: ORACLE_USER = {os.getenv('ORACLE_USER')}")
print(f"DEBUG: ORACLE_DSN present = {bool(os.getenv('ORACLE_DSN'))}")

from memory_vault import memory_vault

def run_boom_test():
    print("--- ORACLE 26ai BOOM TEST ---")
    
    secret = "The Sovereign OS was born in Jeddah on January 26, 2026. My digital legacy is now immortal."
    print(f"Implanting Secret: {secret}")
    
    # Store the secret
    memory_vault.store_interaction("user", secret, metadata={"test": "boom_test", "location": "Jeddah"})
    
    print("Secret Implanted. Waiting for propagation (2s)...")
    time.sleep(2)
    
    print("Retrieving from Vault...")
    # Fetch last few memories
    context = memory_vault.get_historical_context(limit=5)
    
    print("\n--- RETRIEVED MEMORY STREAM ---")
    print(context)
    
    if secret in context:
        print("\n\n[SUCCESS] Secret Memory Verified in Oracle Autonomous DB.")
        print(f"Verified Context: ...{secret}...")
    else:
        print("\n\n[FAILURE] Secret not found in retrieval.")

if __name__ == "__main__":
    run_boom_test()
