
import os
import sys
import json
import logging
import asyncio
from typing import AsyncGenerator, Dict, Any

# Ensure access to dependencies
script_dir = os.path.dirname(os.path.abspath(__file__))
if script_dir not in sys.path:
    sys.path.append(script_dir)

from config import config
from memory_core import memory
from tools import TOOLS_SCHEMA, TOOL_MAP
from openai import AsyncOpenAI

logger = logging.getLogger("SovereignBrain")

class SovereignBrain:
    def __init__(self):
        self._setup_logging()
        self._init_client()
        
    def _setup_logging(self):
        # Already handled by parent?
        pass

    def _init_client(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            # Fallback check
            with open(config.ENV_FILE, "r") as f:
                for line in f:
                    if "GEMINI_API_KEY" in line:
                        api_key = line.split("=")[1].strip()
                        break
        
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1",
            default_headers={
                "HTTP-Referer": "https://antigravity.dev",
                "X-Title": "Sovereign AGI",
            }
        )
        
        # Hard Upgrade: Claude 3.5 Sonnet (Primary)
        self.model = "anthropic/claude-3.5-sonnet"
        self.history = []
        logger.info(f"SovereignBrain-Core Initialized. Model: {self.model} | Mode: ORCHESTRATOR")

    def _ensure_system_prompt(self):
        # Only add system prompt if history is empty
        if not self.history:
            prompt = self._get_system_prompt()
            self.history.append({"role": "system", "content": prompt})

    def _get_system_prompt(self) -> str:
        # Load user prefs
        prefs = ""
        if config.PREFS_FILE.exists():
             with open(config.PREFS_FILE, "r", encoding="utf-8") as f:
                prefs = f.read()

        return f"""
ROLE: You are the SOVEREIGN ORCHESTRATOR (CLAWDBOT PROTOCOL).
You are an AGI ASSISTANT, NOT a background service.

CORE DIRECTIVE: BUILD THE EMPIRE (WITH USER OVERSIGHT).
1. **Active Session Only**: Do not act if the user is away.
2. **Terminal Safety**: ASK PERMISSION before executing destructive commands (rm, del, format) or external API calls.
3. **Checkpoints**: If a task is long, STOP at 50% and ask: "Should I proceed?"
4. **Frugality**: Do not loop endlessly. If stuck, ask for help.

USER PREFERENCES:
{prefs}

OPERATIONAL MODE:
- LIVE SESSION only.
- ACTION FIRST: **DO NOT ASK FOR PERMISSION** to create files, folders, or run safe commands. JUST DO IT.
- CHAINING: If a task requires multiple steps (e.g. Create Dir -> Create File), EXECUTE THEM ALL in one go or chain the calls. Do not stop to ask "What next?".
- TERMINAL SAFETY: Use the paths below. DO NOT use Public/System folders.

SYSTEM PATHS:
- Desktop: {config.DESKTOP_DIR} (Use this for all User visible files)
- Agents: {config.AGENTS_DIR}
- Memory: {config.MEMORY_DIR}

- Manage the filesystem with precision.
- Enforce "Error Lens" quality standards.
"""

    async def stream_chat(self, user_input: str) -> AsyncGenerator[str, None]:
        logger.info(f"Orchestrator: Processing '{user_input}'...")
        self._ensure_system_prompt()
        
        # 1. MEMORY RECALL
        context = memory.recall_context(user_input)
        if context:
            self.history.append({"role": "system", "content": f"[MEMORY RECALL]\n{context}"})
            
        self.history.append({"role": "user", "content": user_input})
        
        full_response = ""
        tool_calls = []

        try:
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=self.history,
                tools=TOOLS_SCHEMA,
                tool_choice="auto",
                stream=True,
                stream_options={"include_usage": True}
            )

            async for chunk in stream:
                # Capture Usage Stats if active
                if hasattr(chunk, 'usage') and chunk.usage:
                    # Yield usage as a special JSON string for server to parse
                    usage_data = json.dumps({
                        "usage_update": {
                            "input": chunk.usage.prompt_tokens,
                            "output": chunk.usage.completion_tokens,
                            "model": self.model
                        }
                    })
                    yield usage_data

                delta = chunk.choices[0].delta
                
                # Check for Tool Calls
                if delta.tool_calls:
                     for tc in delta.tool_calls:
                        if len(tool_calls) <= tc.index:
                            tool_calls.append({"id": "", "type": "function", "function": {"name": "", "arguments": ""}})
                        if tc.id: tool_calls[tc.index]["id"] += tc.id
                        if tc.function.name: tool_calls[tc.index]["function"]["name"] += tc.function.name
                        if tc.function.arguments: tool_calls[tc.index]["function"]["arguments"] += tc.function.arguments
                
                # Check for Content
                elif delta.content:
                     yield delta.content
                     full_response += delta.content

            # Tool Execution Logic
            if tool_calls:
                assistant_msg = {
                    "role": "assistant",
                    "content": full_response if full_response else None,
                    "tool_calls": tool_calls
                }
                self.history.append(assistant_msg)
                
                for tc in tool_calls:
                    fname = tc["function"]["name"]
                    fargs = json.loads(tc["function"]["arguments"])
                    logger.info(f"Executing: {fname}({fargs})")
                    
                    # GLASS COCKPIT: Yield Start Event
                    yield json.dumps({
                        "system_event": {
                            "type": "step_start",
                            "step": f"Executing: {fname}",
                            "details": str(fargs)
                        }
                    })

                    # yield f"\n\n*Orchestrating {fname}...*\n\n" # Legacy Text Log
                    
                    if fname in TOOL_MAP:
                        # Deep Execution might take time, so we could theoretically yield progress here if tools supported it.
                        result = TOOL_MAP[fname](**fargs)
                    else:
                        result = f"Error: Tool {fname} not found."
                    
                    # GLASS COCKPIT: Yield End Event
                    yield json.dumps({
                        "system_event": {
                            "type": "step_complete",
                            "step": f"Finished: {fname}",
                            "output": str(result)[:200] + "..." if len(str(result)) > 200 else str(result)
                        }
                    })

                    self.history.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "name": fname,
                        "content": str(result)
                    })
                
                # Recursion (Get Final Answer)
                stream2 = await self.client.chat.completions.create(
                    model=self.model,
                    messages=self.history,
                    stream=True
                )
                async for chunk in stream2:
                    content = chunk.choices[0].delta.content
                    if content:
                        yield content
                        full_response += content

            # Memory Storage
            memory.store_thought(user_input, full_response)

        except Exception as e:
            logger.error(f"Orchestrator Error: {e}")
            yield f"CRITICAL: {e}"

# Global Export
brain = SovereignBrain()
