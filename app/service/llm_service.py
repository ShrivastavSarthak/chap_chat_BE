import os
from dotenv import load_dotenv
from langchain_core.messages import AIMessageChunk, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore
from app.service.memory_service import UserContext, recall_user_memories, save_user_memory
from app.tools.tool_schema import TOOL_EXECUTION
from langchain.agents import create_agent
from app.utils.prompts.agent_prompt import GUEST_SYSTEM_PROMPT, USER_SYSTEM_PROMPT
load_dotenv()

api_key = os.getenv("LLM_API_KEY")
if not api_key:
    raise ValueError("Api key not found")

llm = ChatOpenAI(
    model="openai/gpt-4o-mini",
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1",
    temperature=0.7,
    streaming=True,
)

llm_with_tool = llm.bind_tools(TOOL_EXECUTION)
user_store = InMemoryStore()
guest_checkpointer = InMemorySaver()
user_checkpointer = InMemorySaver()


guest_agent = create_agent(
    model=llm,
    tools= TOOL_EXECUTION,
    system_prompt=GUEST_SYSTEM_PROMPT,
    checkpointer=guest_checkpointer
)

user_agent = create_agent(
    model=llm,
    tools=[*TOOL_EXECUTION, save_user_memory, recall_user_memories],
    system_prompt=USER_SYSTEM_PROMPT,
    context_schema=UserContext,
    checkpointer=user_checkpointer,
    store=user_store,
)

async def clear_guest_session(guest_id:str)-> None:
    """Call this in your guest logout endpoint to wipe guest memory."""
    await guest_checkpointer.adelete_thread(f"guest:{guest_id}")


async def call_model(state: MessagesState):
    response = await llm_with_tool.ainvoke(state["messages"])
    return {"messages": [response]}  
 

builder = StateGraph(MessagesState)
builder.add_node("agent", call_model)
builder.add_node("tools", ToolNode(TOOL_EXECUTION))
builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")
chat_graph = builder.compile()

def build_user_agent(checkpointer, store):
    return create_agent(
        model=llm,
        tools=[*TOOL_EXECUTION, save_user_memory, recall_user_memories],
        system_prompt= USER_SYSTEM_PROMPT,
        context_schema=UserContext,
        checkpointer=checkpointer,
        store=store
    )

async def userLLMService(user_id:str ,chat_id:str, user_prompt:str):
    config={
        "configurable": {"thread_id": str(chat_id)},
        "recursion_limit": 8,
    }
    async for message_chunk, _metadata in user_agent.astream(
        {"messages": [{"role": "user", "content": user_prompt}]},
        stream_mode="messages",
        config=config,
        context=UserContext(user_id=str(user_id)),
    ) :
        if (
            isinstance(message_chunk, AIMessageChunk)
            and isinstance(message_chunk.content, str)
            and message_chunk.content
        ):
            yield message_chunk.content


async def guestLLMService(guest_id: str, guest_prompt: str):
    config={
        "configurable":{"thread_id":f"guest:{guest_id}"},
        "recussion_limit":8
    }
    async for message_chunk, _metadata in guest_agent.astream(
        {"messages":[
            {
                "role":"user",
                "content":guest_prompt
            }
        ]},
        stream_mode="messages",
        config=config
    ):
        if(
            isinstance(message_chunk, AIMessageChunk) 
            and isinstance(message_chunk.content, str)
            and message_chunk.content
        ):
            yield message_chunk.content
