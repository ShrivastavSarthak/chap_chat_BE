import uuid
from dataclasses import dataclass
from langchain.tools import ToolRuntime, tool
from cachetools import TTLCache

@dataclass
class UserContext:
    user_id:str

@tool
async def save_user_memory(fact:str, runtime:ToolRuntime[UserContext]) -> str:
    """Save a lasting fact or preference about the user (name, tech stack, preferences) to long-term memory."""
    user_id = runtime.context.user_id
    namespace = ("memories", str(user_id))
    await runtime.store.aput(namespace, str(uuid.uuid4()),{"face":fact})
    return f"Save to long-term memory:{fact}"

@tool
async def recall_user_memories(
    runtime:ToolRuntime[UserContext]
)-> str:
    """Retrieve all saved long-term memories and preferences for the current user."""
    user_id = runtime.context.user_id
    namespace = ("memories",str(user_id))
    items = await runtime.store.asearch(namespace,limit=25)
    if not items:
        return "No saved memories found for this user."
    return "\n".join(f"- {items.value["fact"]}" for item in items)

guest_memory_cache: TTLCache[str, list[dict[str,str]]] = TTLCache(maxsize=1000,ttl=300)

def get_guest_history(guest_id: str) ->list[dict[str,str]]:
    return guest_memory_cache.get(guest_id,[])

def append_guest_dialogue(guest_id:str, user_msg:str, assistant_msg:str) -> None:
    history = guest_memory_cache.get(guest_id,[])
    history.append({"role":"user", "content":user_msg})
    history.append({"role":"assistant", "content":assistant_msg})
    
    guest_memory_cache[guest_id] = history[-20:]
