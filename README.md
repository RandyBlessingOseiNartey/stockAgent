# StockAgent 
### AI-Powered Equity Research System

StockAgent is a multi-agent AI system that generates professional equity research reports for publicly traded companies. Enter a company name or ticker symbol and receive a structured investment brief covering financial analysis, competitive positioning, risk assessment, and a final investment recommendation — all in seconds.

---

## Features

- **Multi-Agent Pipeline** — Specialized agents for data retrieval, ratio computation, and report generation
- **Comprehensive Financial Analysis** — 3 years of income statements, balance sheets, and cash flow statements
- **Porter's Five Forces** — Automated competitive landscape analysis
- **Risk Appetite Personalization** — Reports tailored to Conservative, Moderate, or Aggressive investor profiles
- **Ethical Safeguards** — Built-in scope restrictions prevent misuse
- **Professional Output** — Reports written in institutional equity research language

---

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/RandyBlessingOseiNartey/stockAgent.git
cd stockagent
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install langchain langchain-ollama langchain-community langgraph langchain-tavily python-dotenv requests
```

### 4. Set up your API keys

Create a `.env` file in the project root:

```env
FMP_API_KEY=your_financial_modeling_prep_key
ALPHAVANTAGE_API_KEY=your_alpha_vantage_key
TAVILY_API_KEY=your_tavily_key
```

Get your free API keys here:
- **FMP:** https://financialmodelingprep.com
- **Alpha Vantage:** https://www.alphavantage.co
- **Tavily:** https://tavily.com

### 5. Run the system

```bash
python agent.py
```

You will be prompted:
```
Hi, I'm StockAgent, How may I help you today: Tesla
```

---

## Project Structure

```
stockagent/
├── agent.py                    # Main pipeline
├── tools.py                    # Data retrieval tools
├── other_tools.py              # Deprecated tools (reference only)
├── .env                        # API keys (do not commit)
├── sample_data_clean.json      # Sample retriever output (Tesla, April 2026)
└── system_prompts/
    ├── retriever_agent.txt
    ├── finantial_ratios_agent.txt
    └── investment_brief_agent.txt
```

---

## How It Works

```
Your Query → Retriever Agent → Financial Ratios Agent → Investment Brief Agent → Report
```

**Retriever Agent** — Calls 7 specialized APIs to gather financial statements, market data, competitor information, and recent news. Outputs structured JSON.

**Financial Ratios Agent** — Computes 18 financial ratios across profitability, liquidity, solvency, efficiency, and valuation categories. Outputs enriched JSON.

**Investment Brief Agent** — Runs Porter's Five Forces analysis followed by a full investment brief with 13 mandatory sections including risk matrix, DCF narrative, and final recommendation.

---

## Report Sections

Every generated report includes:

1. Company Overview
2. Executive Summary
3. Financial Highlights
4. Growth & Trend Score (0–100)
5. Market & Sentiment
6. Porter's Five Forces
7. Risk Appetite Analysis
8. Risk Matrix
9. Valuation Insight
10. DCF Narrative
11. Investment Timeline Recommendations
12. Final Recommendation (Bullish / Neutral / Bearish)
13. References

---

## Risk Appetite Options

When running the system, specify your investment profile:

| Profile | Focus |
|---|---|
| `conservative` | Capital preservation, dividends, low beta, strong moats |
| `moderate` | Balanced growth and stability, peer-relative valuation |
| `aggressive` | Maximum growth, TAM analysis, bull case scenarios |

---

## Data Sources

| Source | Data Provided |
|---|---|
| Financial Modeling Prep | Income statements, balance sheets, cash flows, peer companies |
| Alpha Vantage | Ticker resolution, company overview, valuation metrics, analyst ratings |
| Tavily Search | Recent news and market sentiment |

---

## Requirements

- Python 3.11+
- Active internet connection
- API keys for FMP, Alpha Vantage, and Tavily
- Ollama Cloud account (or Groq API key as alternative)

---

## Known Limitations

- Processes one company per session
- Alpha Vantage free tier: 25 requests/day
- No chart generation in current version
- English language output only

---

## License

MIT License — see LICENSE file for details.

---

## Disclaimer

StockAgent is an educational and research tool. Output should not be construed as regulated financial advice. Always conduct your own due diligence before making investment decisions.
