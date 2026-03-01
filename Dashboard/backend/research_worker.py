
import logging
import asyncio
import json
from memory_vault import memory_vault
from brain_orchestrator import orchestrator

logger = logging.getLogger("jarvis")

class ResearchWorker:
    def __init__(self):
        pass

    async def conduct_github_research(self, topic: str):
        """
        1. Ask Gemini CLI to find top 5 repos for the topic.
        2. Summarize findings.
        3. Store in Memory Vault.
        """
        logger.info(f"ResearchWorker: Starting GitHub research on '{topic}'...")
        
        prompt = (
            f"Please research GitHub for the top 5 most relevant repositories for '{topic}'. "
            "For each repo, provide the Name, URL, and a brief summary of why it's useful. "
            "Format the output as a JSON list of objects if possible, or structured text."
        )
        
        # Use Orchestrator's Gemini CLI capability
        result = await orchestrator._ask_gemini_cli(prompt)
        
        # Store the raw result in memory
        memory_vault.store_interaction(
            role="research_worker", 
            content=f"GitHub Research Results for '{topic}':\n{result}",
            metadata={"source": "github_research", "topic": topic}
        )
        
        logger.info("ResearchWorker: Research complete and stored.")
        return result

research_worker = ResearchWorker()
