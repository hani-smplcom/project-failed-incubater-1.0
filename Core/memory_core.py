
import json
import logging
import time
from pathlib import Path
from typing import List, Dict, Any
from config import config

# Configure Logging
logger = logging.getLogger("MemoryCore")

class VectorVault:
    def __init__(self):
        self.memory_file = config.MEMORY_DIR / "vector_store.json"
        self._load_memory()
        
    def _load_memory(self):
        """Loads memory from JSON store."""
        if self.memory_file.exists():
            try:
                with open(self.memory_file, "r", encoding="utf-8") as f:
                    self.store = json.load(f)
            except Exception as e:
                logger.error(f"Failed to load memory store: {e}")
                self.store = []
        else:
            self.store = []
            
    def _save_memory(self):
        """Persists memory to JSON store."""
        try:
            with open(self.memory_file, "w", encoding="utf-8") as f:
                json.dump(self.store, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save memory store: {e}")

    def store_thought(self, input_text: str, output_text: str, tags: List[str] = None):
        """Logs an interaction sequence into long-term memory."""
        entry = {
            "timestamp": time.time(),
            "input": input_text,
            "output": output_text,
            "tags": tags or []
        }
        self.store.append(entry)
        # Keep last 1000 entries for lightweight perf, or implement rotation
        if len(self.store) > 1000:
            self.store = self.store[-1000:]
            
        self._save_memory()
        logger.info(f"Memory Stored: {input_text[:50]}...")

    def recall_context(self, query: str, limit: int = 3) -> str:
        """
        Retrieves relevant context. 
        (Currently implements Keyword Match - Upgrade to Vector Embeddings in Phase 3)
        """
        # Simple keyword matching for V1 stability
        query_words = set(query.lower().split())
        scored_entries = []
        
        for entry in self.store:
            score = 0
            text = (entry.get("input", "") + " " + entry.get("output", "")).lower()
            for word in query_words:
                if word in text:
                    score += 1
            if score > 0:
                scored_entries.append((score, entry))
                
        # Sort by score descending
        scored_entries.sort(key=lambda x: x[0], reverse=True)
        
        top_results = scored_entries[:limit]
        if not top_results:
            return ""
            
        context_str = "RELEVANT PAST MEMORIES:\n"
        for _, item in top_results:
            context_str += f"- User asked: '{item['input']}' -> System did: '{item['output'][:100]}...'\n"
            
        return context_str

# Global Instance
memory = VectorVault()
