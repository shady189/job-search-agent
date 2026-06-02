from agno.agent import Agent
from agno.models.openai import OpenAIChat
def my_tool():
    """This is a tool"""
    return "Tool output"
agent = Agent(model=OpenAIChat(id="gpt-4o"), tools=[my_tool], debug_mode=True)
print("Running agent...")
res = agent.run("Please call the tool")
print(res.content)
