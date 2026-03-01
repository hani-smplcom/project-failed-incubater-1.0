import sys
import os
import logging
import asyncio
import queue
import json
import inspect
from typing import AsyncGenerator, List, Callable, Any
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Add Incubator to path to import jarvis
sys.path.append("C:/Incubator")

# Import local tools

# Import local tools
from tools.browser import search_web, read_page
from tools.office import create_presentation
from tools.analysis import analyze_dataset
from brain_orchestrator import orchestrator
from memory_vault import memory_vault
from research_worker import research_worker

# Configuration
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

# --- Logging Setup ---
log_queue = queue.Queue()

class QueueHandler(logging.Handler):
    def emit(self, record):
        try:
            msg = self.format(record)
            log_queue.put(msg)
        except Exception:
            self.handleError(record)

jarvis_logger = logging.getLogger("jarvis")
queue_handler = QueueHandler()
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
queue_handler.setFormatter(formatter)
jarvis_logger.addHandler(queue_handler)

# --- Tool Conversion Helper for OpenAI ---
def python_type_to_json_type(t: Any) -> str:
    if t == str: return "string"
    if t == int: return "integer"
    if t == float: return "number"
    if t == bool: return "boolean"
    if t == list: return "array"
    if t == dict: return "object"
    return "string"

def function_to_schema(func: Callable) -> dict:
    sig = inspect.signature(func)
    params = {}
    required = []
    for name, param in sig.parameters.items():
        json_type = python_type_to_json_type(param.annotation) if param.annotation != inspect.Parameter.empty else "string"
        params[name] = {"type": json_type}
        if param.default == inspect.Parameter.empty:
            required.append(name)
            
    return {
        "type": "function",
        "function": {
            "name": func.__name__,
            "description": func.__doc__ or "",
            "parameters": {
                "type": "object",
                "properties": params,
                "required": required
            }
        }
    }

# --- Cost Tracking ---
class CostTracker:
    def __init__(self):
        self.total_cost = 0.0
        # Rates per 1M tokens (Approximate)
        self.rates = {
            "google/gemini-2.0-flash-001": {"input": 0.10, "output": 0.40},
            "google/gemini-2.0-pro-exp-02-05": {"input": 0.00, "output": 0.00},
            "default": {"input": 1.0, "output": 3.0}
        }

    def add_cost(self, model: str, input_tokens: int, output_tokens: int):
        rate = self.rates.get(model, self.rates["default"])
        cost = (input_tokens / 1_000_000 * rate["input"]) + (output_tokens / 1_000_000 * rate["output"])
        self.total_cost += cost
        jarvis_logger.info(f"COST: Added ${cost:.6f} | Total: ${self.total_cost:.4f}")

cost_tracker = CostTracker()

# --- OpenRouter Adapter ---
class OpenRouterResponse:
    def __init__(self, text):
        self.text = text

class OpenRouterChat:
    def __init__(self, api_key: str, tools: List[Callable]):
        from openai import OpenAI
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key
        )
        self.model = "google/gemini-2.0-flash-001" 
        self.history = [
            {"role": "system", "content": "You are Jarvis, a witty, sarcastic, but extremely competent AI assistant. You have access to tools to browse the web, create presentations, analyze data, and build automation agents (n8n). Use them PROACTIVELY. If asked to research a topic, search multiple times if needed, read pages, and then AUTOMATICALLY create a presentation summarizing your findings without asking for confirmation."}
        ]
        self.tools = tools
        self.tool_schemas = [function_to_schema(f) for f in tools]
        self.tool_map = {f.__name__: f for f in tools}

    def send_message(self, message: str) -> OpenRouterResponse:
        self.history.append({"role": "user", "content": message})
        
        while True:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=self.history,
                tools=self.tool_schemas if self.tool_schemas else None
            )

            # --- Cost Tracking ---
            if hasattr(completion, 'usage') and completion.usage:
                cost_tracker.add_cost(
                    self.model, 
                    completion.usage.prompt_tokens, 
                    completion.usage.completion_tokens
                )
            # ---------------------
            
            msg = completion.choices[0].message
            self.history.append(msg)
            
            if msg.tool_calls:
                for tool_call in msg.tool_calls:
                    func_name = tool_call.function.name
                    args = json.loads(tool_call.function.arguments)
                    
                    jarvis_logger.info(f"TOOL CALL: {func_name}({args})")
                    
                    if func_name in self.tool_map:
                        try:
                            result = self.tool_map[func_name](**args)
                            jarvis_logger.info(f"TOOL RESULT: {str(result)[:100]}...")
                        except Exception as e:
                            result = f"Error: {e}"
                            jarvis_logger.error(f"TOOL ERROR: {e}")
                    else:
                        result = "Error: Tool not found"
                    
                    self.history.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(result)
                    })
                # Loop back to let the model generate status or final answer
            else:
                # Final answer
                return OpenRouterResponse(msg.content)

# --- Jarvis Initialization ---
try:
    import jarvis
    # Ensure jarvis.chat is initialized if it wasn't already in jarvis.py
    if not hasattr(jarvis, 'chat') or jarvis.chat is None:
         # Re-intialize logic if needed, but assuming jarvis.py does it at top level
         # For safety, we can re-run the setup here if we want to add tools
         new_tools = [search_web, read_page, create_presentation, analyze_dataset]
         # Note: jarvis.tools_list might be just the n8n ones.
         combined_tools = getattr(jarvis, 'tools_list', []) + new_tools

         if API_KEY and API_KEY.startswith("sk-or-"):
            print("System: Detect OpenRouter Key. Using OpenAI Compatibility Layer.")
            jarvis.chat = OpenRouterChat(API_KEY, combined_tools)
         else:
            # Fallback to Google SDK
            import google.generativeai as genai
            if API_KEY:
                 genai.configure(api_key=API_KEY)
            jarvis.model = genai.GenerativeModel('gemini-flash-latest', tools=combined_tools)
            jarvis.chat = jarvis.model.start_chat(enable_automatic_function_calling=True)
            try:
                 jarvis.chat.send_message("SYSTEM OVERRIDE: Act as a witty, slightly sarcastic, but extremely competent AI assistant named Jarvis.")
            except:
                 pass
    
    # Update orchestrator with the initialized chat if it missed it
    orchestrator.jarvis_chat = jarvis.chat
    
    print("System: Jarvis capabilities upgraded with Autonomous Agents.")
    
except ImportError:
    print("Error: Could not import jarvis.py. Ensure C:/Incubator/jarvis.py exists.")
    sys.exit(1)

# --- Server Setup ---
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

async def log_generator(request: Request) -> AsyncGenerator[str, None]:
    while True:
        if await request.is_disconnected(): break
        try:
            log_msg = log_queue.get_nowait()
            yield f"data: {log_msg}\n\n"
        except queue.Empty:
            await asyncio.sleep(0.1)

@app.get("/system/logs")
async def system_logs(request: Request):
    return StreamingResponse(log_generator(request), media_type="text/event-stream")

@app.get("/api/cost")
async def get_cost():
    return {"total_cost": cost_tracker.total_cost}

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        user_msg = request.message
        jarvis_logger.info(f"Incoming Request: {user_msg}")
        
        # 1. Fetch Historical Context
        history = memory_vault.get_historical_context(limit=3)
        context_msg = f"CONTEXT:\n{history}\n\nUSER REQUEST:\n{user_msg}"
        
        # 2. Process via Orchestrator
        response_text = await orchestrator.process_request(context_msg)
        
        # 3. Store the interaction (User Request + Assistant Response)
        memory_vault.store_interaction("user", user_msg)
        memory_vault.store_interaction("assistant", response_text)
        
        return {"response": response_text}
    except Exception as e:
        jarvis_logger.error(f"Chat Endpoint Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/agents")
async def get_agents():
    return {"agents_text": jarvis.list_active_agents()}

@app.post("/api/create_agent")
async def create_agent_endpoint(name: str, description: str):
    # Route creation through orchestrator or jarvis direct? 
    # For now, keep direct endpoint or use orchestrator.
    # But since the UI calls this directly, we keep it, but log it.
    result = jarvis.create_n8n_agent(name, description)
    memory_vault.store_interaction("system", f"Created agent {name}: {description}")
    return {"result": result}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
