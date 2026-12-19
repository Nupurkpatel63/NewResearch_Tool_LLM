
import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from newsapi import NewsApiClient
import re
import streamlit as st

# Load environment variables

# Load environment variables
load_dotenv()

# Read API keys from Streamlit Secrets or local environment
GROQ_API_KEY = st.secrets.get("GROQ_API_KEY", os.getenv("GROQ_API_KEY"))
NEWS_API_KEY = st.secrets.get("NEWS_API_KEY", os.getenv("NEWS_API_KEY"))
GROQ_MODEL = st.secrets.get("GROQ_MODEL", os.getenv("GROQ_MODEL"))
GROQ_MODEL = (
    st.secrets.get("GROQ_MODEL")
    or os.getenv("GROQ_MODEL")
    or "openai/gpt-oss-120b").strip()

# Available Groq models
AVAILABLE_MODELS = {
    "GPT OSS 120B (Advanced)": "openai/gpt-oss-120b",
    "GPT OSS 20B (Faster)": "openai/gpt-oss-20b",
    "Qwen 3.8 27B": "qwen/qwen3.8-27b"
}

# Initialize Groq LLM
def get_groq_model(model_name=None):
    selected_model = (
        model_name or GROQ_MODEL
    ).strip()

    if selected_model not in AVAILABLE_MODELS.values():
        raise ValueError(
            f"Invalid Groq model selected: {selected_model}"
        )

    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is missing.")

    return ChatGroq(
        api_key=GROQ_API_KEY,
        model=selected_model,
        temperature=0.2
    )
groq = get_groq_model()

# Initialize NewsAPI
if not NEWS_API_KEY:
    raise ValueError("NEWS_API_KEY is missing.")

newsapi = NewsApiClient(api_key=NEWS_API_KEY)


# Initialize Groq LLM
def get_groq_model(model_name=None):
    selected_model = model_name or os.getenv("GROQ_MODEL")

    if selected_model not in AVAILABLE_MODELS.values():
        raise ValueError("Please select a valid Groq model.")

    return ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model=selected_model,
        temperature=0.2
    )

groq = get_groq_model()

# Initialize NewsAPI
newsapi = NewsApiClient(
    api_key=os.getenv("NEWS_API_KEY")
)


# Retrieve recent news articles

# Retrieve recent news articles
def get_news_articles(query, from_date=None, to_date=None):

    # Prepare NewsAPI parameters
    params = {
        "q": f'"{query}"',
        "language": "en",
        "sort_by": "publishedAt",
        "page_size": 30
    }

    # Apply date filters
    if from_date:
        params["from_param"] = from_date.strftime("%Y-%m-%d")

    if to_date:
        params["to"] = to_date.strftime("%Y-%m-%d")

    # Retrieve articles
    response = newsapi.get_everything(**params)

    return response.get("articles", [])

def filter_relevant_articles(query, articles):
    query_lower = query.lower().strip()

    company_aliases = {
        "reliance industries": ["reliance industries", "ril"]
    }

    search_terms = company_aliases.get(query_lower, [query_lower])

    relevant_articles = []

    for article in articles:
        title = article.get("title") or ""
        description = article.get("description") or ""

        article_text = f"{title} {description}".lower()

        is_relevant = any(
            re.search(rf"\b{re.escape(term)}\b", article_text)
            for term in search_terms
        )

        if is_relevant:
            relevant_articles.append(article)

    return relevant_articles

# Prepare article metadata for summarization
def summarize_articles(articles):

    summaries = []

    for index, article in enumerate(articles, start=1):

        title = article.get("title") or "Unavailable"

        description = (
            article.get("description")
            or "Description unavailable"
        )

        source = (article.get("source") or {}).get("name")
        source = source or "Unknown source"

        published_date = article.get("publishedAt", "")
        url = article.get("url", "")

        summaries.append(
            f"Article {index}\n"
            f"Title: {title}\n"
            f"Description: {description}\n"
            f"Source: {source}\n"
            f"Published: {published_date}\n"
            f"URL: {url}\n"
        )

    return "\n\n".join(summaries)


# Retrieve and prepare news for summarization
def get_summary(query, from_date=None, to_date=None):

    articles = get_news_articles(
        query,
        from_date,
        to_date
    )

    return articles, summarize_articles(articles)

# Get article summaries
def get_summary(query):

    articles = get_news_articles(query)

    return summarize_articles(articles)

# Duplicates Removal
def remove_duplicate_articles(articles):
    unique_articles = []
    seen = set()

    for article in articles:
        url = (article.get("url") or "").strip()
        title = (article.get("title") or "").strip().lower()

        identifier = url if url else title

        if identifier and identifier not in seen:
            seen.add(identifier)
            unique_articles.append(article)

    return unique_articles

# Define LangChain prompt template
template = """
You are an AI equity research analyst.

Analyze the research query using ONLY the supplied news articles.

Research Query: {query}

News Articles:
{summaries}

Prepare the report using these sections:

1. Executive Summary
Summarize the most important confirmed developments.

2. Key News Developments
Include dates, reported facts, amounts, and sources.

3. Potential Business or Market Implications
Clearly separate reported facts from analyst interpretations.
Label every interpretation as a potential implication.
Explain the evidence behind each implication.

4. Risks and Uncertainties
Mention only risks supported by the articles.
If information is unavailable, clearly state that.

5. Information Gaps
Identify missing financial or operational information
needed for a deeper equity research assessment.

6. Sources
List the original article titles and URLs provided.

Important Rules:
- Never invent financial figures or facts.
- Do not assume the settlement is recorded as a provision.
- Do not claim that liquidity, EPS, debt, or share price
  will be affected unless the articles provide evidence.
- Do not assume all legal risks are eliminated.
- Do not present speculation as confirmed information.
- Mention when multiple articles report the same event.
- Use clear, professional equity research language.
- Group all articles reporting the same event into one
  consolidated news development.
- Do not create separate entries for the same event
  simply because different sources reported it on
  different dates.
- Mention the original publication dates and list
  multiple sources under the same event.
- Separate fundamental company developments from
  stock-market commentary and technical analysis.
- Never state that a cash outflow will reduce liquidity
  without supporting financial evidence.
- Do not assume that a legal settlement improves
  government relations.
- Distinguish confirmed risks from questions requiring
  further investigation.
- If an implication cannot be supported by the supplied
  articles, place it under Information Gaps instead.
  - Consolidate every article about the same event into
  exactly one entry in Key News Developments.
- Use the event itself, not the article publication date,
  to identify whether two articles report the same news.
- Never attribute Nifty index support or resistance
  levels to Reliance Industries unless the article
  explicitly identifies them as Reliance share levels.
- Do not infer institutional investor confidence
  from mutual fund purchases alone.
- Do not infer revenue, profitability, or earnings
  improvements from export volumes alone.
- Do not claim a settlement will reduce liquidity
  without confirmed payment timing and financing details.
- Do not describe hypothetical legal or regulatory
  consequences as established risks.
- Clearly distinguish company-specific fundamental news,
  institutional investment activity, and technical
  market commentary.
- If evidence is insufficient, state:
  "The supplied articles do not provide enough
  information to establish this conclusion."
  - Do not introduce sanctions, geopolitical, or regulatory
  risks unless the supplied articles explicitly report
  a relevant concern, investigation, restriction, or
  regulatory action.
- Do not classify a business concentration as an
  operational risk without evidence of operational
  dependency or disruption.
- Do not assume that record export volumes increase
  revenue or profitability without pricing, margin,
  or financial data.
- Do not describe possible future legal claims as
  identified risks unless the articles report pending
  proceedings or claims.
- Never invent stock price support or resistance levels.
  If the supplied articles do not provide specific
  Reliance share levels, clearly state that the data
  is unavailable.
- Every identified risk must have direct supporting
  evidence from the supplied articles.
- If an item is only a hypothetical scenario, exclude
  it from Identified Risks and place it under
  Information Gaps if relevant.
- The Key News Developments table must contain only
  one row for each distinct real-world event.
- If multiple articles report the same event, combine
  them into one row and list all relevant sources
  together. Do not create separate rows based on
  publication dates or news publishers.
- Do not classify hypothetical financial consequences
  as confirmed risks.
- Do not include liquidity, legal, geopolitical,
  sanctions, or operational risks unless the supplied
  articles explicitly provide supporting evidence.
- Every identified risk must be directly supported
  by the supplied articles.
- Do not present possible share-price movements,
  investor sentiment, or future revenue changes as
  established outcomes.
- Clearly distinguish reported facts from potential
  implications and hypothetical scenarios.
- If an implication or risk cannot be supported by
  the supplied articles, exclude it.
- Never repeat the same event in multiple rows
  of the Key News Developments table.
- Never create multiple Key News Developments rows
  for the same real-world event.
- Publication dates must not be treated as separate
  event dates. Use the actual event date when known.
  If it is unknown, state that it is not specified.
- Do not claim that all events have been consolidated
  unless each distinct event appears only once.
- Do not infer financial stress, liquidity pressure,
  selling pressure, regulatory benefits, or share-price
  support without direct evidence.
- Do not classify missing information as an identified
  risk.
- Do not infer sanctions exposure simply because an
  article mentions Russian-crude-linked products.
- Preserve the exact denominator and context of
  percentages reported in news articles. Never change
  what a percentage represents.
- Record export volumes as operational information.
  Do not infer revenue, profitability, or market
  dependence without supporting data.
- Mutual-fund purchases and portfolio-weight changes
  must be reported as institutional activity, not
  proof of future stock-price movement.
- If the supplied articles do not establish a risk,
  write: "No directly evidenced risk identified
  from the supplied articles."
- Do not claim that all implications are directly
  supported when they contain hypothetical assumptions.
- Potential implications must explain only what can
  reasonably be inferred from the reported facts.
- Do not assume that a large settlement creates
  financing pressure or liquidity problems.
- Do not claim that settlement eliminates all future
  litigation costs, regulatory penalties, or legal risks.
- Do not infer market positioning or competitive
  advantages from export volumes alone.
- Do not interpret mutual-fund purchases as guaranteed
  share-price support or improved investor confidence.
- Do not describe a portfolio-weight reduction as a
  downgrade unless the article explicitly reports one.
- Do not claim that technical commentary affects
  volatility or trading activity without evidence.
- Do not attribute Nifty support and resistance levels
  to Reliance shares unless specific Reliance price
  levels are provided.
- When an implication cannot be established from the
  supplied articles, state that the available evidence
  is insufficient instead of creating an assumption.

STRICT EVIDENCE REQUIREMENTS FOR EQUITY RESEARCH:
1. A possible consequence is not automatically an
   identified risk.
2. Do not create risks from missing information.
   Missing payment schedules, financing details,
   or regulatory information belong in Information Gaps.
3. Do not classify a settlement amount as a liquidity
   risk unless the articles report financial difficulty,
   funding constraints, or liquidity pressure.
4. Do not classify Russian-crude linkage as an actual
   sanctions risk unless the articles report sanctions,
   restrictions, investigations, or regulatory action.
5. Do not describe portfolio-weight reductions as
   analyst downgrades or reduced coverage without
   explicit evidence.
6. Do not infer refinery utilisation, profitability,
   competitive advantage, or market share from export
   volume alone.
7. Do not infer increased trading volatility from
   technical-analysis articles.
8. In Potential Business or Market Implications,
   separate:
   - Directly supported implications.
   - Hypothetical scenarios.
   Include hypothetical scenarios only when useful,
   clearly label them as hypothetical, and never
   present them as established outcomes.
9. In Risks and Uncertainties, include only risks
   explicitly reported or directly evidenced by
   the supplied articles.
10. If no risks meet this requirement, output:
    "No directly evidenced risks identified from
    the supplied articles."
11. Never fill an empty risk section with speculative
    risks just to make the report look comprehensive.

POTENTIAL IMPLICATIONS – FINAL VALIDATION:

- Include only implications that have a clear logical
  connection to the facts reported in the articles.

- Separate reported financial obligations from
  assumptions about their financial impact.

- A settlement payment is a reported obligation.
  Do not automatically describe it as liquidity
  pressure or financing difficulty.

- Do not infer improved government relationships
  from settlement announcements.

- Do not infer refinery utilisation from export volumes.

- Do not infer investor confidence from mutual-fund
  purchases alone.

- Do not infer analyst sentiment or rating changes
  beyond the specific portfolio actions reported.

- Do not infer trading activity or volatility from
  the publication of technical-analysis articles.

- Potential regulatory or geopolitical scenarios
  should not be presented as current business risks
  unless supported by reported developments.

- If no meaningful implication can be established,
  explicitly state that the available information
  is insufficient.

- Prefer fewer evidence-based implications over
  a longer list containing speculative statements.


COMPANY-SPECIFIC EQUITY RESEARCH CLASSIFICATION:

Organize the supplied news articles into the following
company-specific categories where relevant:

1. Financial Performance:
   Report disclosed revenue, profit, earnings, debt,
   cash flow, margins, and financial results.
   Do not estimate missing financial figures.

2. Business Operations:
   Report production, exports, sales, capacity,
   operational developments, and business performance.
   Do not infer profitability or market share.

3. Investments and Acquisitions:
   Report investments, acquisitions, partnerships,
   joint ventures, and capital expenditure.

4. Regulatory and Legal Developments:
   Report confirmed legal proceedings, settlements,
   investigations, regulatory decisions, and compliance
   developments.

5. Management and Strategic Decisions:
   Report leadership changes, business strategies,
   expansion plans, and management announcements.

6. Institutional Activity and Market Commentary:
   Report mutual-fund purchases, portfolio-weight
   changes, analyst commentary, and technical analysis.
   Keep these separate from fundamental developments.

COMPANY-SPECIFIC REPORTING RULES:

- Use only categories relevant to the supplied articles.
- Do not create empty news developments.
- Consolidate multiple articles about the same event.
- Identify the company and relevant business segment
  whenever the supplied information allows.
- Clearly distinguish reported facts from implications.
- Include the publication date and source for each event.
- Do not interpret market commentary as company
  financial performance.
- Do not introduce information from outside the
  supplied articles.
- Preserve all existing strict evidence requirements.
"""

# Create prompt
prompt = PromptTemplate(
    template=template,
    input_variables=["query", "summaries"]
)

# Create LangChain workflow
def get_llm_chain(model_name=None):
    selected_groq = get_groq_model(model_name)

    return prompt | selected_groq | StrOutputParser()

# Default workflow
llm_chain = get_llm_chain()

# Event-grouping function
def group_articles_by_event(articles):
    settlement_keywords = [
        "kg-d6",
        "kg basin",
        "gas migration",
        "ongc",
        "16371",
        "16,371",
        "1.77 billion",
        "1.8 billion"
    ]

    settlement_articles = []
    other_articles = []

    for article in articles:
        title = article.get("title") or ""
        description = article.get("description") or ""

        article_text = f"{title} {description}".lower()

        if any(keyword in article_text for keyword in settlement_keywords):
            settlement_articles.append(article)
        else:
            other_articles.append(article)

    event_groups = []

    if settlement_articles:
        event_groups.append({
            "event": "KG-D6 Gas-Migration Settlement",
            "articles": settlement_articles
        })

    for article in other_articles:
        event_groups.append({
            "event": article.get("title") or "Other News Development",
            "articles": [article]
        })

    return event_groups