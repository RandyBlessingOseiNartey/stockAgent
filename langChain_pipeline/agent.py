from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from langchain_core.runnables import RunnableLambda
from dotenv import load_dotenv
import os
from tools import (
    get_income_statement,
    get_balance_sheet,
    get_cash_flow,
    resolve_ticker_symbol,
    get_company_overview,
    get_stock_peers,
    tavily
)

load_dotenv()




#model=ChatGoogleGenerativeAI(model='gemini-2.5-flash-lite', temperature=1.0)



model = ChatOllama(
    model="minimax-m2.7",
    temperature=0,
    base_url='https://ollama.com'
    # other params...
)


inputs = input("Hi, I'm StockAgent, How may I help you today: ")







retriever_agent_toolset=[get_income_statement,
    get_balance_sheet,
    get_cash_flow,
    resolve_ticker_symbol,
    get_company_overview,
    get_stock_peers,
    tavily]



#THIS IS NECESSARY FOR CROSS PLATFORM INTEGRATION
def load_prompt(file_name: str) -> str:
    base_path = os.path.join(os.path.dirname(__file__), "system_prompts")
    file_path = os.path.join(base_path, file_name)

    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def user_message(user_message:str):
    message={"messages": [{"role": "user", "content": user_message}]}
    return message
    
user_message_runnable=RunnableLambda(user_message)

retriever_agent_prompt = load_prompt("retriever_agent.txt")
financial_ratios_agent_prompt = load_prompt("finantial_ratios_agent.txt")
investment_brief_agent_prompt = load_prompt("investment_brief_agent.txt")



def retriever_agent(user_message):
    agent = create_agent(model=model, tools=retriever_agent_toolset, system_prompt=retriever_agent_prompt)
    max_retries = 5
    for attempt in range(max_retries):
        response = agent.invoke(user_message)
        content = response["messages"][-1].content
        if isinstance(content, str) and content.strip():
            break
        print(f"[retriever_agent]: Empty content, retrying... (attempt: {attempt + 1}/{max_retries})")
    else:
        content = "Error: retriever_agent failed to produce a response after multiple attempts."
    
    return {"messages": [{"role": "user", "content": content}]}
    

retriever_agent_runnable= RunnableLambda(retriever_agent)



def financial_ratios_agent(from_retriever):
    agent=create_agent(model=model, system_prompt=financial_ratios_agent_prompt)
    response=agent.invoke(from_retriever)
    content = response["messages"][-1].content  # Extract the text
    return {"messages": [{"role": "user", "content": content}]}

financial_ratios_agent_runnable= RunnableLambda(financial_ratios_agent)





def investment_brief_agent(from_porters_five_forces_agent):
    agent=create_agent(model=model, system_prompt=investment_brief_agent_prompt)
    response=agent.invoke(from_porters_five_forces_agent)
    content = response["messages"][-1].content  # Extract the text
    return content

investment_brief_agent_runnable= RunnableLambda(investment_brief_agent)



agentic_pipeline = user_message_runnable | retriever_agent_runnable | financial_ratios_agent_runnable | investment_brief_agent_runnable 
response=agentic_pipeline.invoke(inputs)
print(response)
