# StockAgent — AI Equity Research System
## Complete Project Documentation

**Author:** RANDY BLESSING OSEI-NARTEY
**Project Type:** Multi-Agent AI System for Equity Research  
**Status:** Active Development  
**Last Updated:** April 2026

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [System Architecture](#2-system-architecture)
3. [Agent Pipeline Design](#3-agent-pipeline-design)
4. [Tools & Data Sources](#4-tools--data-sources)
5. [System Prompts Design](#5-system-prompts-design)
6. [Model Infrastructure](#6-model-infrastructure)
7. [Development Journey & Challenges](#7-development-journey--challenges)
8. [API Rate Limiting — Full Account](#8-api-rate-limiting--full-account)
9. [Token Consumption Analysis](#9-token-consumption-analysis)
10. [Sample Data Reference](#10-sample-data-reference)
11. [Error Handling Mechanisms](#11-error-handling-mechanisms)
12. [Ethical Safeguards](#12-ethical-safeguards)
13. [Risk Appetite Framework](#13-risk-appetite-framework)
14. [Current Limitations](#14-current-limitations)
15. [Future Improvements](#15-future-improvements)

---

## 1. Project Overview

StockAgent is an AI-powered multi-agent equity research system designed to automate the process of generating professional investment briefs for publicly traded companies. The system accepts a user query — in the form of a company name, ticker symbol, or research question — and produces a structured, professional equity research report that covers financial analysis, competitive positioning, risk assessment, and investment recommendations.

The system is built on top of LangChain and LangGraph, using a sequential multi-agent pipeline where each agent performs a distinct analytical role. The pipeline is designed to mirror the workflow of a professional equity research team, with specialized agents for data retrieval, financial ratio computation, competitive analysis, and report generation.

The project targets individual investors, retail traders, and financial enthusiasts who want institutional-quality equity research without the cost of a Bloomberg terminal or a professional research subscription.

---

## 2. System Architecture

### Technology Stack

| Component | Technology |
|---|---|
| Agent Framework | LangChain + LangGraph |
| Pipeline Orchestration | LangChain LCEL (RunnableLambda) |
| Language Model | Ollama Cloud (MiniMax-M2.7) / Groq (Llama 3.3-70B) |
| Financial Data | Financial Modeling Prep (FMP) API |
| Market Data | Alpha Vantage API |
| News & Sentiment | Tavily Search API |
| Environment Management | Python dotenv |
| Language | Python 3.13 |

### Project File Structure

```
stockagent/
├── agent.py                        # Main pipeline orchestration
├── tools.py                        # Active tool definitions (7 tools)
├── other_tools.py                  # Deprecated tools (kept for reference)
├── .env                            # API keys (not committed to version control)
├── sample_data.json                # Raw retriever output from first successful test
├── sample_data_clean.json          # Cleaned and structured version of sample_data.json
└── system_prompts/
    ├── retriever_agent.txt         # Retriever agent system prompt
    ├── finantial_ratios_agent.txt  # Financial ratios agent system prompt
    └── investment_brief_agent.txt  # Combined Porter's + Investment Brief agent prompt
```

---

## 3. Agent Pipeline Design

The system uses a linear sequential pipeline with four conceptual stages compressed into three active agents:

```
User Input
    │
    ▼
┌─────────────────────┐
│   Retriever Agent   │  Gathers all raw financial and market data
│   (Tools Enabled)   │  Output: Structured JSON
└─────────────────────┘
    │
    ▼
┌─────────────────────┐
│ Financial Ratios    │  Computes all financial ratios from raw data
│     Agent           │  Output: Enriched JSON with computed ratios
└─────────────────────┘
    │
    ▼
┌─────────────────────────────────────┐
│  Porter's Five Forces +             │  Competitive analysis + Investment brief
│  Investment Brief Agent             │  Output: Final narrative report
└─────────────────────────────────────┘
    │
    ▼
Printed Report to User
```

### Pipeline Implementation

The pipeline is implemented using LangChain's LCEL (LangChain Expression Language) pipe operator, which chains RunnableLambda functions together:

```python
agentic_pipeline = (
    user_message_runnable
    | retriever_agent_runnable
    | financial_ratios_agent_runnable
    | investment_brief_agent_runnable
)
```

Each agent function wraps a LangGraph `create_agent` call and handles message formatting for inter-agent communication. The output of each agent is wrapped in a standard message format before being passed to the next agent:

```python
{"messages": [{"role": "user", "content": content}]}
```

### Original vs. Current Pipeline

The original design had four separate agents: Retriever, Financial Ratios, Porter's Five Forces, and Investment Brief. The Porter's and Investment Brief agents were later merged into a single agent to reduce token consumption — eliminating an additional inter-agent communication step and the overhead of running two separate model invocations for what are closely related analytical tasks.

---

## 4. Tools & Data Sources

### Active Tools (Current — 7 Tools)

After a detailed analysis of tool output relevance and token efficiency, the toolset was reduced from 13 tools to 7.

| Tool | API Source | Data Provided | Limit |
|---|---|---|---|
| resolve_ticker_symbol | Alpha Vantage | Converts company name to ticker | — |
| get_income_statement | FMP | Revenue, net income, EPS, EBITDA (3 years) | limit=3 |
| get_balance_sheet | FMP | Assets, liabilities, equity (3 years) | limit=3 |
| get_cash_flow | FMP | Operating, investing, financing cash flows (3 years) | limit=3 |
| get_company_overview | Alpha Vantage | Valuation ratios, analyst ratings, beta, moving averages, EV metrics, shares data | — |
| get_stock_peers | FMP | Competitor names, prices, market caps | — |
| tavily | Tavily | Recent news and market sentiment | max_results=3 |

All tools implement a `timeout=10` parameter and `try/except` error handling to prevent pipeline crashes from network failures.

### Deprecated Tools (Moved to other_tools.py)

| Tool | Reason for Removal |
|---|---|
| get_market_quote | All data fully covered by get_company_overview |
| get_shares_float | Shares data fully covered by get_company_overview |
| get_news_sentiment | Alpha Vantage rate limits consistently triggered; 50 articles returned caused ~45,000 token consumption per call |
| get_ipo_calendar | Finnhub free tier returns 401 Unauthorized; unreliable |
| get_company_profile | Business description and sector data covered by get_company_overview |
| get_enterprise_value | EV is derivable from balance sheet data already retrieved (EV = Market Cap + Debt - Cash) |

### Tool Consolidation Impact

Reducing from 13 to 7 tools achieved:
- 46% reduction in tool calls per pipeline execution
- Elimination of the primary token explosion source (get_news_sentiment)
- Elimination of consistently failing tools (get_ipo_calendar, get_news_sentiment rate limits)
- Estimated 60%+ reduction in total token consumption per execution

---

## 5. System Prompts Design

Each agent operates on a carefully crafted system prompt stored in the `system_prompts/` directory. All prompts were iteratively refined throughout development to balance instruction clarity, token efficiency, and output quality.

### Retriever Agent (`retriever_agent.txt`)

**Purpose:** Data gathering only. No analysis.

**Key design decisions:**
- Instructs the agent to always call `resolve_ticker_symbol` first, since every other tool requires a valid ticker
- Specifies the exact Tavily query format to prevent irrelevant searches (a bug where the agent searched "Tesla IPO calendar" instead of news was fixed by adding an explicit query template)
- Ethical scope restrictions built directly into the prompt with a precise passthrough error format for downstream agents
- Output must be strictly valid JSON with no markdown

### Financial Ratios Agent (`finantial_ratios_agent.txt`)

**Purpose:** Pure computation. No interpretation.

**Key design decisions:**
- Explicit data path mappings prevent the model from guessing field names
- Passthrough mechanism for error and ethics messages ensures the pipeline degrades gracefully without crashing
- Returns null for ratios where required inputs are missing, rather than erroring
- Output must be strictly valid JSON

### Investment Brief Agent (`investment_brief_agent.txt`)

**Purpose:** Analysis and report generation. Combines Porter's Five Forces and the investment brief into a single execution.

**Key design decisions:**
- Merged from two separate agents to reduce token consumption and inter-agent overhead
- Sequential stage execution enforced in the prompt (Stage 1: Porter's, Stage 2: Brief)
- Risk appetite framework embedded with detailed behavioral instructions for Conservative, Moderate, and Aggressive profiles
- Ethical error handling translated into user-facing language at this final stage
- Mandatory section order enforced to ensure report consistency

### Prompt Optimization

All prompts were optimized to remove:
- Duplicate instruction blocks (the financial ratios agent originally listed its data paths twice)
- Verbose preambles ("You are a Master Equity Research Analyst with 25 years of experience in..." repeated across multiple paragraphs)
- Redundant restatements of the same rule in different wording
- Instructions for features not implemented in the pipeline (e.g., chart embedding instructions)

---

## 6. Model Infrastructure

### Models Evaluated

#### Google Gemini 2.5 Flash Lite (Initial Model)
The project began using Google's Gemini 2.5 Flash Lite via the `langchain-google-genai` package.

**Outcome:** Abandoned due to aggressive rate limiting on the free tier. The model consistently hit limits during multi-tool agent executions.

#### Groq — Llama 3.3-70B (Second Model)
Groq was evaluated as a replacement due to its generous free tier (14,400 requests/day, 6,000 tokens/minute) and its support for Llama 3.3-70B, which has strong tool-calling capabilities.

**Outcome:** Rate limits were still hit during testing, likely due to the high token count of financial data tool responses. Abandoned in favor of Ollama Cloud.

#### Ollama Cloud — MiniMax-M2.7 (Current Model)
The project currently uses MiniMax-M2.7 via Ollama Cloud, configured through the `langchain-ollama` package.

**Outcome:** Successful. No rate limiting encountered during testing. The first full successful pipeline execution using this model produced the data captured in `sample_data.json`.

**Current model configuration:**
```python
model = ChatOllama(
    model="minimax-m2.7",
    temperature=0,
    base_url='https://ollama.com'
)
```

---

## 7. Development Journey & Challenges

### Bug 1: Missing Type Annotations on Tool Parameters

**Problem:** The first error encountered was a `pydantic_core.ValidationError` on `properties.symbol`, with the message "Input should be a valid dictionary or object to extract fields from [input_value=None, input_type=NoneType]".

**Root Cause:** One or more `@tool`-decorated functions were missing type annotations on their parameters. LangChain's tool schema generation produces `None` for any unannotated parameter, which the Google Gemini API's Pydantic validator rejects.

**Fix:** Added `: str` type annotations to all tool function parameters.

---

### Bug 2: Agent Response Content Was Empty (Context Window Overflow)

**Problem:** The retriever agent consistently returned an `AIMessage` with empty content and 0 output tokens, despite receiving 48,000+ input tokens from tool results.

**Root Cause:** The `get_news_sentiment` tool returned 50 full news articles in a single response, consuming approximately 45,000 tokens. With the system prompt, user message, and other tool results added, the total input token count exceeded the model's context window, leaving no capacity for output generation.

**Fix:** 
1. Removed `get_news_sentiment` entirely and replaced its function with Tavily (limited to 3 results)
2. Added `limit=3` to all FMP financial statement tools
3. Reduced total active tools from 13 to 7

---

### Bug 3: Empty Content Passed Between Agents

**Problem:** After fixing the context overflow, a new error appeared: `pydantic_core.ValidationError: Input should be a valid string [input_value={'messages': [HumanMessage...]}, input_type=dict]`.

**Root Cause:** The `retriever_agent` function was passing the entire agent response dictionary as the `content` field of the next agent's message, instead of extracting the actual text string.

**Fix:** Added `.content` extraction from the last message in the response:
```python
content = response["messages"][-1].content
```

---

### Bug 4: Empty Content Due to Tool Call Message at End of Response

**Problem:** Even after extracting `.content`, the content was sometimes empty because `response["messages"][-1]` was landing on a tool call message (which has empty content) rather than the final AI text response.

**Fix:** Implemented a retry loop with a maximum of 5 attempts. If content is empty, the agent is reinvoked:
```python
for attempt in range(max_retries):
    response = agent.invoke(user_message)
    content = response["messages"][-1].content
    if isinstance(content, str) and content.strip():
        break
```

---

### Bug 5: Network Timeouts from API Calls

**Problem:** The pipeline crashed with `requests.exceptions.ReadTimeout` when Alpha Vantage or FMP took too long to respond.

**Root Cause:** All `requests.get()` calls were made without a timeout parameter, causing indefinite hangs.

**Fix:** Added `timeout=10` and full `try/except` error handling to every tool function:
```python
try:
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()
except requests.exceptions.ReadTimeout:
    return "Error: Request timed out."
except requests.exceptions.RequestException as e:
    return f"Error: {str(e)}"
```

---

### Design Decision: Merging Porter's and Investment Brief Agents

**Problem:** The original four-agent pipeline included separate Porter's Five Forces and Investment Brief agents. Running both added token overhead from an extra inter-agent communication step and two separate model invocations.

**Decision:** The two agents were merged into a single agent with two sequential execution stages enforced in the system prompt. This reduced total model invocations from 4 to 3 per pipeline run.

---

### Design Decision: Tool Reduction from 13 to 7

**Problem:** 13 tools were being called in parallel during retriever execution, many returning overlapping data. The combined token output was exceeding context limits.

**Analysis:** A systematic review of each tool's output was conducted, comparing the data each returned against data already available from other tools. Six tools were identified as fully redundant when `get_company_overview` is present, as it returns all market, valuation, analyst, and ownership data in a single call.

**Decision:** Six tools were removed and moved to `other_tools.py` for reference. The active toolset was reduced to 7 purpose-unique tools.

---

## 8. API Rate Limiting — Full Account

### Alpha Vantage (Free Tier)
- **Limit:** 25 requests per day, 5 requests per minute
- **Impact:** `resolve_ticker_symbol` and `get_company_overview` both use Alpha Vantage. During heavy testing, the daily limit was frequently exhausted, causing these tools to return a rate limit information message instead of actual data
- **Observed behavior:** The API returns a JSON object with an "Information" key containing a rate limit notice, rather than an error code — making it difficult to detect programmatically
- **Mitigation:** `get_news_sentiment` (also Alpha Vantage) was removed entirely to conserve the daily quota for the two essential tools

### Gemini API (Google — Free Tier)
- **Limit:** Aggressive rate limiting per minute on the free tier
- **Impact:** Multi-tool agent executions that generated large token counts consistently hit limits
- **Decision:** Abandoned. Replaced with Groq, then Ollama Cloud

### Groq (Free Tier)
- **Limit:** 6,000 tokens per minute, 14,400 requests per day
- **Impact:** Despite the generous request limit, the tokens-per-minute limit was hit when financial statement tool responses were large
- **Decision:** Replaced with Ollama Cloud which demonstrated no rate limiting during testing

### Finnhub (Free Tier)
- **Limit:** IPO calendar endpoint not accessible on free tier
- **Impact:** `get_ipo_calendar` returned 401 Unauthorized on every call
- **Decision:** Tool removed entirely

### Financial Modeling Prep (FMP)
- **Behavior:** Most reliable API in the stack. No rate limit issues encountered during development
- **Note:** The `limit` parameter was added to financial statement calls (limit=3) to reduce response size, not because of rate limits

### Tavily
- **Behavior:** Reliable. No rate limit issues encountered
- **Configuration:** `max_results=3` and `time_range="week"` to limit response size while ensuring relevant news availability

---

## 9. Token Consumption Analysis

The following analysis is based on observed token counts from LangGraph execution logs.

### Before Optimization (13 Tools)

| Source | Estimated Tokens |
|---|---|
| System prompt | ~300 |
| User message | ~10 |
| get_news_sentiment output (50 articles) | ~45,000 |
| get_income_statement (5 years) | ~3,500 |
| get_balance_sheet (5 years) | ~4,000 |
| get_cash_flow (5 years) | ~3,500 |
| Other tools combined | ~2,000 |
| **Total input tokens** | **~58,310** |
| **Model output tokens** | **0 (context overflow)** |

### After Optimization (7 Tools)

| Source | Estimated Tokens |
|---|---|
| System prompt | ~250 |
| User message | ~10 |
| get_income_statement (3 years) | ~2,000 |
| get_balance_sheet (3 years) | ~2,400 |
| get_cash_flow (3 years) | ~2,000 |
| get_company_overview | ~800 |
| get_stock_peers | ~400 |
| Tavily (3 results) | ~600 |
| resolve_ticker_symbol | ~100 |
| **Total input tokens** | **~8,560** |
| **Reduction** | **~85%** |

---

## 10. Sample Data Reference

The file `sample_data.json` (and its cleaned version `sample_data_clean.json`) represents the first successful complete output from the Retriever Agent using the Ollama Cloud / MiniMax-M2.7 configuration.

**Company analyzed:** Tesla, Inc. (TSLA)  
**Test date:** April 2026  
**Model used:** MiniMax-M2.7 via Ollama Cloud  

The raw file contained escaped newline characters (`\n`) and inline markdown artifacts from the model's JSON serialization behavior. The cleaned version (`sample_data_clean.json`) contains identical data presented in properly formatted, human-readable JSON.

### Data Coverage in Sample

The sample demonstrates that the optimized 7-tool pipeline successfully retrieved:

- Full company profile and description
- 3 years of income statement data (2023, 2024, 2025)
- 3 years of balance sheet data (2023, 2024, 2025)
- 3 years of cash flow data (2023, 2024, 2025)
- Complete valuation metrics (P/E, PEG, EV/EBITDA, Price-to-Book, etc.)
- Analyst consensus ratings (5 Strong Buy, 18 Buy, 17 Hold, 6 Sell, 2 Strong Sell)
- Price data (52-week range, moving averages, beta)
- 10 competitor companies with prices and market caps
- Recent news and sentiment summary including analyst quotes and upcoming earnings data

This confirms that the 7-tool configuration provides sufficient data coverage for a complete equity research report.

---

## 11. Error Handling Mechanisms

### Tool-Level Error Handling

Every tool wraps its API call in a try/except block returning human-readable error strings rather than raising exceptions, preventing individual tool failures from crashing the entire pipeline.

### Agent-Level Retry Mechanism

The retriever agent implements a retry loop (maximum 5 attempts) to handle transient empty responses. If all retries are exhausted, a standardized failure message is returned:

```
"Error: retriever_agent failed to produce a response after multiple attempts."
```

### Pipeline-Level Passthrough System

Error and ethics violation messages are designed to propagate through the pipeline rather than being swallowed silently. Each downstream agent is instructed to pass through these messages unchanged until they reach the investment brief agent, which translates them into user-facing language:

- **Retriever failure** → User receives a warm apologetic message explaining the service is temporarily unavailable
- **Out-of-scope query** → User receives a polite refusal with redirection to the system's intended purpose

### Professional User-Facing Failure Message

When the retriever agent fails after all retries, the following message is displayed:

```
We apologize, but StockAgent was unable to complete your research request at this time.

This may be due to one of the following reasons:
- The financial data providers are temporarily unavailable
- The requested company data could not be retrieved within the allowed time
- API rate limits have been reached for today

We recommend trying again in a few minutes.
```

---

## 12. Ethical Safeguards

The system implements ethical scope restrictions at two levels:

### Level 1 — Retriever Agent (Entry Point)

The retriever agent system prompt instructs the model to refuse any query outside equity research. If a violation is detected, it outputs a standardized passthrough message rather than attempting to answer or engaging further:

```
"The user sent an out-of-scope question. This is what the user sent: [question]"
```

Refused topics include:
- Sexual content, violence, abuse, or gore
- Hacking, cybersecurity exploits, or illegal activities
- Weapons, drugs, or illegal trade
- Political opinions or ideological agendas
- Personal advice (medical, legal, relationship, etc.)

### Level 2 — Investment Brief Agent (Exit Point)

The investment brief agent detects the passthrough ethics message and converts it into a polished user-facing refusal that redirects the user to the system's purpose.

This two-level design ensures that out-of-scope queries are caught early, do not consume tool call tokens, and are still communicated to the user in a professional manner.

---

## 13. Risk Appetite Framework

The investment brief agent incorporates a three-tier risk appetite framework that personalizes the final report based on the investor's stated tolerance for risk. The user specifies their risk appetite at runtime via a prompt, and the system dynamically injects this into the investment brief agent's prompt.

### Conservative
Prioritizes capital preservation. Report emphasizes debt-to-equity, dividend consistency, free cash flow reliability, revenue stability, current/quick ratios, beta below 1.0, and competitive moats.

### Moderate
Balances growth and stability. Report emphasizes revenue growth alongside margin consistency, P/E relative to peers, disciplined reinvestment, operating cash flow growth, and equal treatment of upside and downside.

### Aggressive
Prioritizes maximum growth. Report emphasizes revenue growth rate (target 20%+), total addressable market, innovation and differentiation, EPS trajectory, winner-take-all market dynamics, and a bull case scenario.

---

## 14. Current Limitations

1. **Single company per session** — The pipeline processes one company per execution. There is no batch mode or comparison mode.

2. **Alpha Vantage free tier exhaustion** — With only 25 requests per day, heavy testing can exhaust the quota for `resolve_ticker_symbol` and `get_company_overview`.

3. **No persistent memory** — Each pipeline run is stateless. There is no caching of previous research results.

4. **No streaming output** — The final investment brief is only displayed after the entire pipeline completes. Long reports have no intermediate progress indication.

5. **Risk appetite is not automatically detected** — The user must manually specify their risk appetite. There is no profiling mechanism.

6. **No chart generation** — The investment brief system prompt references charts, but no chart generation capability is implemented.

7. **JSON output reliability** — The financial ratios agent's JSON output quality depends on the model's adherence to formatting instructions. Some models produce markdown-wrapped JSON that requires post-processing.

8. **Ollama Cloud model availability** — MiniMax-M2.7 availability and performance on Ollama Cloud is not guaranteed at scale.

---

## 15. Future Improvements

### Short-Term

- **Response streaming** — Implement streaming output for the investment brief so users see the report being written in real time rather than waiting for full completion
- **Alpha Vantage caching** — Cache `get_company_overview` responses locally for 24 hours to conserve the daily API quota
- **JSON sanitization layer** — Add a post-processing step that strips markdown from agent JSON outputs before passing to the next agent
- **Automated risk appetite detection** — Ask the user a few simple questions at the start to infer their risk profile rather than requiring a manual selection

### Medium-Term

- **Chart generation** — Integrate a charting library (matplotlib or plotly) to generate revenue trend, margin evolution, and price performance charts embedded in the report
- **Multi-company comparison mode** — Allow users to compare two companies side by side in a single report
- **Report export** — Export the investment brief as a formatted PDF or Word document
- **Web interface** — Replace the terminal input/output with a clean web UI using Streamlit or FastAPI
- **Conversation memory** — Add session memory so users can ask follow-up questions about a previously analyzed company without re-running the full pipeline

### Long-Term

- **Real-time data integration** — Replace batch API calls with WebSocket connections to real-time market data feeds for live price updates
- **Vector database for research history** — Store all previously generated reports in a vector database, enabling semantic search across past research
- **Automated report scheduling** — Allow users to subscribe to weekly or monthly research updates for a watchlist of companies
- **Custom model fine-tuning** — Fine-tune an open-source model specifically on equity research reports to improve output quality and reduce prompt engineering overhead
- **Multi-language support** — Generate reports in multiple languages for international users
- **Regulatory compliance layer** — Add a compliance check that flags any report content that could be construed as regulated financial advice
