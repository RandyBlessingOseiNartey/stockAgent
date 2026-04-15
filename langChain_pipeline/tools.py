import requests
import os
from dotenv import load_dotenv
from langchain_tavily import TavilySearch
load_dotenv()
from langchain.tools import tool




alphavantage_api_key = os.getenv("ALPHAVANTAGE_API_KEY")
fmp_api_key= os.getenv("FMP_API_KEY")
finhub_api_key= os.getenv("FINHUB_API_KEY")


@tool
def resolve_ticker_symbol(company_name: str):
    """
    Use this tool to find the stock ticker symbol for a company.

    This tool searches for a company name and returns matching ticker symbols.
    It may return multiple matches, so the most relevant result is usually the first one.

    Use this when:
    - The user provides a company name instead of a ticker
    - You need to determine the correct ticker before calling other financial tools

    Input should be a company name (e.g., "Microsoft", "Tesla").
    """
    url = "https://www.alphavantage.co/query"
    params = {
        "function": "SYMBOL_SEARCH",
        "keywords": company_name,
        "apikey": alphavantage_api_key
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ReadTimeout:
        return "Error: Request to Alpha Vantage timed out. Try again later."
    except requests.exceptions.RequestException as e:
        return f"Error: {str(e)}"






@tool
def get_income_statement(symbol: str):
    """
    Use this tool to retrieve a company's income statement.

    This includes key financial metrics such as:
    - Revenue
    - Net income
    - Gross profit
    - Operating expenses

    Use this when analyzing a company's profitability and performance over time.
    Input should be a stock ticker symbol (e.g., TSLA, AAPL).
    """
    url = "https://financialmodelingprep.com/stable/income-statement"
    params = {
        "symbol": symbol,
        "apikey": fmp_api_key,
        "limit": 3
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ReadTimeout:
        return "Error: Request to Financial Modeling Prep timed out. Try again later."
    except requests.exceptions.RequestException as e:
        return f"Error: {str(e)}"









@tool
def get_balance_sheet(symbol: str):
    """
    Use this tool to retrieve a company's balance sheet.

    This includes:
    - Assets
    - Liabilities
    - Shareholder equity

    Use this when evaluating a company's financial position and stability.
    Input should be a stock ticker symbol.
    """
    url = "https://financialmodelingprep.com/stable/balance-sheet-statement"
    params = {
        "symbol": symbol,
        "limit": 3,
        "apikey": fmp_api_key
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ReadTimeout:
        return "Error: Request to Financial Modeling Prep timed out. Try again later."
    except requests.exceptions.RequestException as e:
        return f"Error: {str(e)}"








@tool
def get_cash_flow(symbol: str):
    """
    Use this tool to retrieve a company's cash flow statement.

    This includes:
    - Operating cash flow
    - Investing cash flow
    - Financing cash flow

    Use this when analyzing how cash moves in and out of a company.
    Input should be a stock ticker symbol.
    """
    url = "https://financialmodelingprep.com/stable/cash-flow-statement"
    params = {
        "symbol": symbol,
        "limit": 3,
        "apikey": fmp_api_key
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ReadTimeout:
        return "Error: Request to Financial Modeling Prep timed out. Try again later."
    except requests.exceptions.RequestException as e:
        return f"Error: {str(e)}"













@tool
def get_company_overview(symbol: str):
    """
    Retrieve company overview including industry, description, and fundamentals.
    """
    url = "https://www.alphavantage.co/query"
    params = {
        "function": "OVERVIEW",
        "symbol": symbol,
        "apikey": alphavantage_api_key
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ReadTimeout:
        return "Error: Request to Alpha Vantage timed out. Try again later."
    except requests.exceptions.RequestException as e:
        return f"Error: {str(e)}"










@tool
def get_stock_peers(symbol: str):
    """
    Retrieve peer companies to analyze competition and substitutes.
    """
    url = "https://financialmodelingprep.com/stable/stock-peers"
    params = {
        "symbol": symbol,
        "apikey": fmp_api_key
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ReadTimeout:
        return "Error: Request to Financial Modeling Prep timed out. Try again later."
    except requests.exceptions.RequestException as e:
        return f"Error: {str(e)}"









tavily = TavilySearch(
    max_results=5,
    topic="finance",
    include_answer=True,
    search_depth="basic",
    time_range="day",
    include_domains=[
        "bloomberg.com",
        "reuters.com",
        "finance.yahoo.com",
        "marketwatch.com",
        "cnbc.com",
        "seekingalpha.com"
    ])