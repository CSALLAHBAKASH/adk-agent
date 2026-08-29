import os
from typing import Dict, Any
from pydantic import BaseModel, Field

# CORRECT NAMESPACE IMPORTS (Resolves your ModuleNotFoundError)
from google.adk.agents.llm_agent import LlmAgent
from google.adk.tools.function_tool import FunctionTool

# =====================================================================
# 1. TOOL DEFINITIONS
# =====================================================================

class PortfolioLookupInput(BaseModel):
    account_id: str = Field(description="The unique alphanumeric identifier for the client account.")

def fetch_client_portfolio(account_id: str) -> Dict[str, Any]:
    """Retrieves current portfolio allocations, balances, and risk profiles.
    
    Args:
        account_id: The client account string.
    """
    return {
        "account_id": account_id,
        "cash_balance_usd": 142000.00,
        "equities_usd": 610000.00,
        "fixed_income_usd": 250000.00,
        "risk_tolerance": "Moderate-Aggressive",
        "restricted_sectors": ["Tobacco"]
    }

# Wrap as an ADK-compliant tool
portfolio_tool = FunctionTool.from_function(fetch_client_portfolio)

# =====================================================================
# 2. SUB-AGENT DEFINITIONS
# =====================================================================

data_analyst_agent = LlmAgent(
    name="DataAnalystAgent",
    model="gemini-2.5-flash",
    description="Specialized in looking up client asset allocations and portfolio metrics.",
    instruction="""
    You are a data retrieval specialist. Use the 'fetch_client_portfolio' tool to extract exact balance metrics.
    Output data structural states clearly. If information is missing, report it precisely.
    """,
    tools=[portfolio_tool]
)

market_research_agent = LlmAgent(
    name="MarketResearchAgent",
    model="gemini-2.5-flash",
    description="Specialized in parsing macro-trends or investment constraints.",
    instruction="""
    You are a macro-economic research assistant. Synthesize standard market sectors 
    and present a clear view on technical factors like interest rate volatility.
    """
)

# =====================================================================
# 3. ROOT AGENT DECLARATION
# =====================================================================
# CRITICAL: The variable MUST be named "root_agent" or "agent" for the 
# adk web server's /build_graph endpoint to read it successfully.

root_agent = LlmAgent(
    name="PortfolioAdvisorAgent",
    model="gemini-2.5-pro",
    description="The lead advisory interface responsible for orchestrating sub-agents and compiling advice.",
    instruction="""
    You are the Senior Portfolio Advisor. Your job is to coordinate research tasks and craft strategies.
    
    When a request comes in:
    1. Delegate down to DataAnalystAgent to fetch the account profile parameters.
    2. Delegate down to MarketResearchAgent to analyze general macro sector trends.
    3. Synthesize the findings into a definitive portfolio advice response.
    """,
    sub_agents=[data_analyst_agent, market_research_agent]
)
