import httpx
import asyncio
from mcp.server.fastmcp import FastMCP
import notifications
from langchain_groq import ChatGroq
from langchain_core.tools import tool

mcp=FastMCP("reminder")
model=ChatGroq(model=" ",temperature=0.7)


# async def reminder(time:int,message:str):
#     """set a reminder to notify the user for a certain task at a specified time"""
#     await asyncio.sleep(time)
#     noti=notifications.notify(
#         title="Reminder",
#         message=message,
#         app_name="MCP Reminder",
#         timeout=10
#     )
    # return f"Reminder: {message}"
# async def calendar(date:str,event:str):
#     """set a reminder to notify the user about any specific task on tye mention date and mention time"""
@mcp.tool()
@tool
async def reminder(time:int,message:str):
    """set a reminder to notify the user for a certain task at a specified time"""
    await asyncio.sleep(time)
    noti=notifications.notify(
        title="Reminder",
        message=message,
        app_name="MCP Reminder",
        timeout=10
    )
    return f"Reminder set successfully: {message}"
model_bind_tools=model.bind_tools([reminder])
inp=input("how can i help you?")
# def time(input:str):
#     """extract the time that mention into the query and return it"""
#     System_prompt="""
#     You are a helpful assistant that can extract the time that mention into the query and return it
    
#     user_prompt={input}
#     """
# def prompt(time:str):
#     """by using the time you have to made the mcp tool call to set the reminder"""
#     System_prompt="""
#     you are an helpful assistant and you ahve to made a mcp tool call that generates a reminder afyer the action is done you ahve to respond ot to the user"""
    
response=model_bind_tools.invoke({"messages":[{"role":"user","content":inp}]})
if hasattr(response,'tool_calls') and response.tool_calls:
    tool_name=response.tool_calls[0]['name']
    if tool_name=="reminder":
        result=await reminder(response.tool_calls[0]['args']['time'],response.tool_calls[0]['args']['message'])
        print(result)
    else:
        print("Invalid tool call")
    final_response=model.invoke({
        "messages":[
            {"role":"user","content":inp},
            {"role":"assistant","content":str(response.content),"tool_calls":response.tool_calls}
        ]
    })    
    print(final_response.content)

asyncio.run(reminder())
