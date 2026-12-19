# AI Equity Research News Tool

## 1. Project Overview

The AI Equity Research News Tool is a Python-based application that retrieves recent financial and business news articles based on user-provided research queries and generates concise summaries using a Large Language Model (LLM).

The application helps equity research analysts identify important industry developments, company updates, business opportunities, and potential market risks.

## 2. Technologies Used

- **Python:** Core programming language.
- **LangChain:** Framework for building LLM-powered applications.
- **Groq:** Provides access to the Large Language Model.
- **NewsAPI:** Retrieves recent news articles.
- **Streamlit:** Builds the interactive web application.
- **python-dotenv:** Manages environment variables and API credentials.

## 3. Project Structure

```text
NewResearch_Tool_LLM/
│
├── app.py
├── langchain_config.py
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## 4. Installation and Setup

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd NewResearch_Tool_LLM
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

## 5. API Configuration

The application requires two API keys:

- Groq API key: Used for AI-powered news summarization.
- NewsAPI key: Used to retrieve news articles.

Create a `.env` file in the project root directory:

```dotenv
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
NEWS_API_KEY=e58953aaa245428cb664660e300c2276
```

Replace the placeholder values with your actual API credentials.

**Security:** Never upload the `.env` file or expose API keys in public repositories.

## 6. Application Workflow

1. The user enters a company name, industry, or research topic.
2. NewsAPI retrieves relevant news articles.
3. The application extracts article titles, descriptions, sources, publication dates, and URLs.
4. LangChain prepares the research prompt.
5. Groq processes the retrieved article information using the configured LLM.
6. The application generates a structured news summary.
7. Streamlit displays the summary and retrieved article information.

## 7. Application Usage

Run the application using:

```bash
python -m streamlit run app.py
```

Open the local application in a browser:

```text
http://localhost:8501
```

Enter a research query and click **Get News**.

The application displays:
- Executive summary
- Key news developments
- Potential business and market implications
- Risks and uncertainties
- Sources and article links

## 8. Sample Research Queries

- Artificial intelligence investments
- Electric vehicle market
- Semiconductor industry
- Reliance Industries
- Global supply chain disruptions

## 9. Testing and Validation

The application was tested for:

- Basic application functionality.
- Multiple company and industry research queries.
- Empty query validation.
- Unrelated queries.
- News retrieval and summarization.
- Source links and publication dates.
- API errors, unavailable models, rate limits, and network failures.

## 10. Limitations

- News availability depends on the NewsAPI subscription plan.
- News descriptions may not contain the complete article.
- The relevance of retrieved articles depends on the search query and NewsAPI results.
- AI-generated summaries may omit important details or misinterpret incomplete information.
- Potential market implications are analytical interpretations, not confirmed financial outcomes.
- Important financial and business claims should be verified against original news articles and reliable sources.
- API availability and usage limits depend on the respective service providers.

## 11. Future Enhancements

- Add company-specific financial metrics and stock market data.
- Implement advanced news relevance filtering.
- Add sentiment analysis for news articles.
- Generate downloadable PDF research reports.
- Add historical news tracking and trend analysis.
- Deploy the application to a cloud platform.

## 12. Conclusion

The AI Equity Research News Tool combines news retrieval, Large Language Models, and an interactive Streamlit interface to support preliminary equity research. It provides a convenient way to collect and summarize business news while highlighting potential market implications and risks.
