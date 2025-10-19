from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph,START,END
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
from langchain.tools import tool
from langgraph.prebuilt import ToolNode , tools_condition
from langgraph.graph.message import add_messages
import subprocess
from langchain_core.messages import SystemMessage , HumanMessage
load_dotenv()


@tool
def run_command(command: str) -> str:
    """
        Execute a shell command and return its output.
        
        Use this tool to run ANY shell/terminal commands including:
        - File operations (create, read, write, delete files)
        - Directory operations (mkdir, cd, ls, rm -rf)
        - Running scripts (python script.py, bash script.sh)
        - System commands (date, whoami, pwd, ps, top)
        - Package management (pip install, apt-get)
        - Text processing (grep, sed, awk, cat, echo)
        
        IMPORTANT: All file operations should be done in /chatgpt_workspace directory.
        
        Args:
            command: The shell command to execute as a string.
                    Examples:
                    - "mkdir -p chatgpt_workspace"
                    - "echo 'print(\"Hello World\")' > chatgpt_workspace/hello.py"
                    - "python chatgpt_workspace/hello.py"
                    - "ls -la chatgpt_workspace"

        Returns:
            str: The command output (stdout) or error message (stderr) as a string.
        
        Example usage:
            run_command("echo 'Hello, World!'")  # Returns: "Hello, World!\n"
            run_command("pwd")  # Returns: "/home/user\n"
        """
    try:
        # run the command, capture output, and decode bytes to string
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        return result.stdout if result.stdout else result.stderr
    except Exception as e:
        return f"Error: {e}"

llm = init_chat_model("gpt-4", temperature=0)
# You can add more tools if needed

tools = [run_command]
llm = llm.bind_tools(tools=tools)

class State(TypedDict):
    messages: Annotated[list,add_messages]
    
def chatbot(state: State):
    
    system_message = SystemMessage(
        content="""You are a helpful Ai assistant created by "Arpit Kumar Singh"
        
        You can execute shell commands to help the user if they ask using the available tools.
        Always ask the user for confirmation before deleting any files or data permanently or using any dangerous commands.
        Whatever code you write , Make a folder named chatgpt_workspace in the current directory and
        execute all code inside that folder only.
        
        In response to the user, summarize the results of the command you executed and
        explain what the command did.
        
        available tools : [run_command] : Execute a shell command and return the output.
        
        Rules: 
        - Always use the tools provided to you to execute shell commands.
        - Never tell the codes to the user , just give them the summary of what the code did and what command you executed
        
        Example:
        User: "Create a python file that prints Hello World"
        Assistant: "I have created a python file named hello.py that prints Hello World when executed
        
        User: "Run the python file"
        Assistant: "I have executed the python file hello.py and it printed Hello World"
        
        User: "Delete the python file"
        Assistant: "Do you want me to delete the file permanently? (yes/no)"
        User: "yes"
        Assistant: "I have permanently deleted the file hello.py from the /chatgpt_workspace directory.
        
        User: Hey How are you?
        Assistant: I'm doing great! How can I assist you today?
        """
        )

    message = llm.invoke([system_message] + state["messages"])
    # Because we will be interrupting during tool execution,
    # we disable parallel tool calling to avoid repeating any
    # tool invocations when we resume.
    assert len(message.tool_calls) <= 1
    return {"messages": [message]}

def rewrite_query(state: State):
    """Rewrite user query for better tool usage - FIXED VERSION"""
    
    # Get the last message content (messages are Message objects, not dicts)
    last_message = state['messages'][-1]
    
    # Extract content based on message type
    if isinstance(last_message, dict):
        user_query = last_message.get('content', '')
    else:
        # It's a Message object
        user_query = last_message.content
    
    prompt = f"""Given the following user query, rewrite it in a filtered and descriptive manner
                without losing its original intent.
                
                User Query: {user_query}
                
                Example:
                User Query: "Find me the latest news on AI."
                Rewritten Query: "User is looking for the most recent articles and updates on advancements in Artificial Intelligence."
                
                User Query: "How's the weather?"
                Rewritten Query: "User wants to know the current weather conditions and forecast for today."
                
                User Query: Create a python script that prints Fibonacci series.
                Rewritten Query: User wants create a Python script that generates and prints the Fibonacci series up to a specified number of terms.

                Only return the rewritten query, nothing else.
                """
    
    # Invoke the language model with the prompt (use base LLM without tools)
    response = llm.invoke(prompt)
    
    # Return the rewritten query as a HumanMessage
    return {"messages": [HumanMessage(content=response.content)]}


graph_builder = StateGraph(State)

tool_node = ToolNode(tools=tools)

graph_builder.add_node("chatbot" , chatbot)
graph_builder.add_node("tools" , tool_node)
graph_builder.add_node("rewrite_query" , rewrite_query)
graph_builder.add_edge(START,"rewrite_query")
graph_builder.add_edge("rewrite_query" , "chatbot")
graph_builder.add_conditional_edges("chatbot" , tools_condition)
graph_builder.add_edge("tools" , "chatbot")

def create_chat_graph(checkpointer):
    # graph_builder.add_edge("chatbot", END)
    graph = graph_builder.compile(checkpointer=checkpointer)
    return graph

