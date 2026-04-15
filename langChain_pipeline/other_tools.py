
import requests
import os
from dotenv import load_dotenv
from langchain_tavily import TavilySearch
load_dotenv()
from langchain.tools import tool
from datetime import datetime, timedelta



alphavantage_api_key = os.getenv("ALPHAVANTAGE_API_KEY")
fmp_api_key= os.getenv("FMP_API_KEY")
finhub_api_key= os.getenv("FINHUB_API_KEY")





@tool
def get_market_quote(symbol: str):
    """
    Use this tool to get the latest stock price and market data.

    This includes:
    - Current price
    - Day high/low
    - Volume
    - Price changes

    Use this when the user asks for current stock price or market performance.
    Input should be a stock ticker symbol (e.g., TSLA).
    """
    url = "https://financialmodelingprep.com/stable/quote"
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
    
    
    
    
    







@tool
def get_news_sentiment(symbol: str):
    """
    Use this tool to retrieve recent news and sentiment analysis for a company.

    This includes:
    - Latest news articles
    - Market sentiment (positive, negative, neutral)

    Use this when the user asks about:
    - Why a stock is going up or down
    - Recent events affecting a company

    Input should be a stock ticker symbol (e.g., TSLA).
    """
    url = "https://www.alphavantage.co/query"
    params = {
        "function": "NEWS_SENTIMENT",
        "tickers": symbol,
        "apikey": alphavantage_api_key,
        "earnings" : "earnings",
        "limit": 5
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
def get_enterprise_value(symbol: str):
    """
    Use this tool to retrieve a company's enterprise value.

    Enterprise value includes:
    - Market capitalization
    - Debt
    - Cash

    Use this when evaluating the total value of a company,
    especially for valuation and acquisition analysis.

    Input should be a stock ticker symbol.
    """
    url = "https://financialmodelingprep.com/stable/enterprise-values"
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
def get_shares_float(symbol: str):
    """
    Use this tool to retrieve information about a company's shares.

    This includes:
    - Number of shares outstanding
    - Float shares (shares available for trading)

    Use this when analyzing market liquidity and stock supply.

    Input should be a stock ticker symbol.
    """
    url = "https://financialmodelingprep.com/stable/shares-float"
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
