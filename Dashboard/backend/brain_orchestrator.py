
import logging
import asyncio
import subprocess
import json
import sys
from typing import Dict, Any

# Ensure we can import jarvis from Core
import os
core_path = os.path.join(os.path.dirname(__file__), '..', '..', 'Core')
sys.path.append(os.path.abspath(core_path))
import jarvis

logger = logging.getLogger("jarvis")

class BrainOrchestrator:
    def __init__(self):
        # jarvis.py is now stateless/functional
        pass
        
    async def process_request(self, message: str) -> str:
        """
        Routes the user message to the appropriate brain (Jarvis or Gemini CLI).
        """
        intent = self._classify_intent(message)
        logger.info(f"Orchestrator: Request '{message}' classified as {intent}")
        
        if intent == "N8N_OPS":
            return await self._ask_jarvis(message)
        elif intent == "SYSTEM_OPS":
            return await self._ask_gemini_cli(message)
        else:
            # Default to Jarvis for general chat or if ambiguous
            return await self._ask_jarvis(message)

    def _classify_intent(self, message: str) -> str:
        """
        Simple keyword-based intent classifier. 
        In a real Sovereign OS, this would be an LLM call.
        """
        msg_lower = message.lower()
        
        # Keywords for N8N / Jarvis
        n8n_keywords = ["agent", "n8n", "workflow", "create", "deploy", "webhook", "automation", "list"]
        
        # Keywords for Local System / Research / Gemini CLI
        system_keywords = ["research", "search", "file", "edit", "code", "run", "terminal", "github", "repo", "find"]
        
        # Heuristic scoring
        n8n_score = sum(1 for k in n8n_keywords if k in msg_lower)
        system_score = sum(1 for k in system_keywords if k in msg_lower)
        
        if system_score > n8n_score:
            return "SYSTEM_OPS"
        return "N8N_OPS"

    async def _ask_jarvis(self, message: str) -> str:
        try:
            # Use the new Sovereign Loop exposed by jarvis.py
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(None, lambda: jarvis.process_command(message))
            return response
        except Exception as e:
            logger.error(f"Jarvis Error: {e}")
            return f"Error contacting Jarvis: {e}"

    async def _ask_gemini_cli(self, message: str) -> str:
        """
        Pipes the request to the Right-Brain 'aichat' CLI tool.
        """
        try:
            logger.info("Orchestrator: Delegating to Right-Brain (aichat)...")
            
            # Construct the command
            # User requested ./aichat as the command path, mapping to absolute root
            # Using Gemini 2.0 Pro Exp (Right Brain)
            cmd = ["aichat", "-m", "google/gemini-2.0-pro-exp-02-05", message]
            
            # Run the command asynchronously
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await proc.communicate()
            
            if stdout:
                output = stdout.decode().strip()
                logger.info(f"Right-Brain Output: {output[:100]}...")
                return f"**Right-Brain Report:**\n\n{output}"
            else:
                error = stderr.decode().strip()
                logger.error(f"Right-Brain Error: {error}")
                return f"Right-Brain encountered an error: {error}"
                
        except Exception as e:
            logger.error(f"Orchestrator System Error: {e}")
            return f"Failed to execute Right-Brain (aichat): {e}"

# Global instance
orchestrator = BrainOrchestrator()
