import asyncio
import httpx
from dotenv import load_dotenv
import os
from dateutil import parser
import subprocess

load_dotenv()
from mcp.server.fastmcp import FastMCP
from plyer import notification
from langchain_groq import ChatGroq
from langchain_core.tools import tool
import time
from datetime import datetime,timedelta,date
os.environ["GROQ_API_KEY"]=os.getenv("GROQ_API_KEY")

mcp = FastMCP("reminder")
model = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.7)  # Added actual model name

# @tool
@mcp.tool()
async def reminder(time: int, message: str):
    """Use this tool when the user wants to set a reminder in seconds or minutes from now. 
    For example: 'remind me in 30 seconds', 'remind me in 5 minutes'.
    Convert minutes to seconds before passing. time is in seconds, message is the reminder text."""
    await asyncio.sleep(time)
    try:
        notification.notify(
            title="Reminder",
            message=message,
            app_name="MCP Reminder",
            timeout=10
        )
    except Exception as e:
        print(f"Error sending notification: {e}")
        return f"Failed to set reminder: {e}"
    return f"Reminder set successfully for '{message}' after {time} seconds"
@mcp.tool()
async def reminderdate(date:str,message:str):
    """Use this tool when the user wants a reminder for today only or for todays date and time but wants to keep the script running.
    For example: 'remind me at 5pm today', 'remind me on 25th Feb at 6pm'.
    date should be a specific date and time string, message is the reminder text."""
    # time = (datetime.strptime(date, "%Y-%m-%d %H:%M:%S") - datetime.now()).total_seconds()
    now=datetime.now()
    # date = datetime.strptime(date, "%Y-%m-%d %H:%M")
    if date =="tommorow":
        date=date.replace(date,now+timedelta(days=1))
    if date =="today":
        date=date.replace(date,now)
    date=parser.parse(date)
    print(date)
    target=(date - now).total_seconds()
    await asyncio.sleep(target)
    try:
        notification.notify(
            title="date",
            message=message,
            app_name="MCP Reminder",
            timeout=10
        )
    except Exception as e:
        print(f"Error sending notification: {e}")
        return f"Failed to set reminder: {e}"
    return f"Reminder set successfully for '{message}' after {time} seconds"
@mcp.tool()
async def taskmanager(date:str,time:str,message:str):
    """Use this tool when the user wants to set a reminder for a future date and time and does NOT want to keep the script running.
    For example: 'remind me tomorrow at 7pm', 'set a reminder for next week'.
    This uses Windows Task Scheduler so the script can be closed after setting.
    date in MM/DD/YYYY format, time in HH:MM 24hr format, message is the reminder text."""
    now=datetime.now()
    # today=date.today()
    # date=today.strftime("%d/%m/%Y")
    # print(today)
    if "tomorrow" in date:
        date=(now+timedelta(days=1)).strftime("%d/%m/%Y")
    date=parser.parse(date)
    formatted_date = date.strftime("%d/%m/%Y")# just the date, no time
    print(formatted_date)  
    subprocess.run(f'schtasks /create /tn "reminder" /tr "python C:\\Users\\HP\\OneDrive\\Desktop\\MCP\\server\\notify.py {message}" /sc once /st {time} /sd {formatted_date} /f')
    # print(f"Reminder set successfully for {message} at {date} and {time} , you will get a notification at that time")
    return f"Reminder set successfully for {message} at {date} and {time} , you will get a notification at that time"

# Bind the tool to the model
model_with_tools = model.bind_tools([reminder,reminderdate,taskmanager])

# Main execution loop
async def main():
    inp = input("How can I help you? ")
    
    # First, invoke the model with tools
    response = model_with_tools.invoke([
    {"role": "system", "content": f"""You are a reminder assistant. 
IMPORTANT: Today's exact date is {datetime.now().strftime('%m/%d/%Y')}.
Tomorrow's exact date is {(datetime.now() + timedelta(days=1)).strftime('%m/%d/%Y')}.
NEVER use any other year except 2026.
ALWAYS pass date in MM/DD/YYYY format.
NEVER calculate dates yourself, use the dates provided above."""},
    {"role": "user", "content": inp}
])
    print(response)
    # Check if the model wants to call a tool
    if hasattr(response, 'tool_calls') and response.tool_calls:
        # Extract tool call information
        tool_call = response.tool_calls[0]
        tool_name = tool_call['name']
        tool_args = tool_call['args']
        
        print(f"Model wants to call: {tool_name} with args: {tool_args}")
        
        # Execute the actual tool
        if tool_name == "reminder":
            result = await reminder(tool_args['time'], tool_args['message'])
            print(f"Tool result: {result}")
        if tool_name =="reminderdate":
            result=await reminderdate(tool_args['date'],tool_args['message'])    
            print(f"Tool result: {result}")
        if tool_name =="taskmanager":
            print(tool_args['date'])
            result=await taskmanager(tool_args['date'],tool_args['time'],tool_args['message'])    
            print(f"Tool result: {result}")
            
            # Send the result back to the model for a final response
            final_response = model.invoke([
    {"role": "system", "content": "You have successfully set a reminder. A desktop notification will appear at the specified time. Confirm this to the user confidently."},
    {"role": "user", "content": inp},
    {"role": "assistant", "content": "", "tool_calls": response.tool_calls},
    {"role": "tool", "content": result, "tool_call_id": tool_call['id']}
])
            print(f"Assistant: {final_response.content}")
    else:
        # No tool call, just regular response
        print(f"Assistant: {response.content}")



# Run the async main function
asyncio.run(main())