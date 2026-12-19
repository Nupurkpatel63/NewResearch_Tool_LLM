
import streamlit as st
from datetime import date, timedelta

from langchain_config import (
    llm_chain,
    get_llm_chain,
    AVAILABLE_MODELS,
    get_news_articles,
    remove_duplicate_articles,
    summarize_articles,
    filter_relevant_articles,
    group_articles_by_event
)
from pdf_generator import generate_pdf_report
from excel_generator import generate_excel_report
from query_manager import (
    load_saved_queries,
    save_query,
    delete_query
)
from historical_analysis import analyze_historical_news
from sentiment_analysis import analyze_sentiment
import hashlib
import hmac

# --------------------------------------------------
# 1. Configure Streamlit page
# --------------------------------------------------

st.set_page_config(
    page_title="AI Equity Research News Tool",
    page_icon="📊",
    layout="wide"
)


# --------------------------------------------------
# USER AUTHENTICATION
# --------------------------------------------------

def verify_password(password, salt, stored_hash):
    entered_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        600000
    ).hex()

    return hmac.compare_digest(entered_hash, stored_hash)


# Initialize login session
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False


# Login page
if not st.session_state.authenticated:

    st.title("🔐 Equity Research Tool Login")
    st.write("Please log in to access the research dashboard.")

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input(
            "Password",
            type="password"
        )

        login_button = st.form_submit_button("Login")

    if login_button:

        auth_config = st.secrets["auth"]

        valid_username = hmac.compare_digest(
            username,
            auth_config["username"]
        )

        valid_password = verify_password(
            password,
            auth_config["salt"],
            auth_config["password_hash"]
        )

        if valid_username and valid_password:
            st.session_state.authenticated = True
            st.success("Login successful!")
            st.rerun()
        else:
            st.error("Invalid username or password.")

    st.stop()


# Logout button
with st.sidebar:
    st.success("Logged in successfully")

    if st.button("🚪 Logout"):
        st.session_state.authenticated = False
        st.rerun()


# --------------------------------------------------
# 2. Initialize session state
# --------------------------------------------------

if "articles" not in st.session_state:
    st.session_state.articles = []

if "summary" not in st.session_state:
    st.session_state.summary = ""

if "research_query" not in st.session_state:
    st.session_state.research_query = ""

# --------------------------------------------------
# 3. Application header
# --------------------------------------------------

st.title("📊 AI Equity Research News Tool")

st.write(
    "Retrieve business news and generate AI-powered "
    "equity research summaries."
)

st.divider()

# --------------------------------------------------
# 4. Research query and date filters
# --------------------------------------------------

st.subheader("Research Configuration")

# Groq Model Selection
st.subheader("🤖 AI Model Selection")

selected_model_label = st.selectbox(
    "Choose Groq Model",
    options=list(AVAILABLE_MODELS.keys()),
    index=0
)

selected_model = AVAILABLE_MODELS[selected_model_label]

st.caption(f"Selected model: {selected_model}")

# Saved Queries
st.subheader("⭐ Saved Research Queries")

saved_queries = load_saved_queries()

if saved_queries:
    selected_query = st.selectbox(
        "Select a saved query",
        options=[""] + saved_queries,
        key="saved_query_selection"
    )

    col_save, col_load, col_delete = st.columns(3)

    with col_load:
        if st.button("📂 Load Query"):
            if selected_query:
                st.session_state.research_input = selected_query
                st.rerun()
            else:
                st.warning("Please select a saved query.")

    with col_delete:
        if st.button("🗑️ Delete Query"):
            if selected_query:
                delete_query(selected_query)
                st.success("Query deleted successfully.")
                st.rerun()
            else:
                st.warning("Please select a query to delete.")

else:
    st.info("No saved queries yet. Save your first research query below.")

# Research Query Input
query = st.text_input(
    "Company or Industry",
    placeholder="Example: Reliance Industries",
    key="research_input"
)

# Save Query
if st.button("⭐ Save Current Query"):
    if query.strip():
        if save_query(query):
            st.success("Research query saved successfully!")
            st.rerun()
        else:
            st.warning("This query is already saved.")
    else:
        st.warning("Please enter a company or industry.")

# Date Filters
col1, col2 = st.columns(2)

with col1:
    start_date = st.date_input(
        "From Date",
        value=date.today() - timedelta(days=7),
        max_value=date.today()
    )

with col2:
    end_date = st.date_input(
        "To Date",
        value=date.today(),
        max_value=date.today()
    )


# --------------------------------------------------
# 5. Retrieve news articles
# --------------------------------------------------

if st.button("🔍 Get News Articles", type="primary"):

    if not query.strip():
        st.warning("Please enter a research query.")

    elif start_date > end_date:
        st.error("From Date cannot be later than To Date.")

    else:
        try:
            with st.spinner("Retrieving news articles..."):

                raw_articles = get_news_articles(
                    query.strip(),
                    start_date,
                    end_date
                )

                articles = filter_relevant_articles(
                    query.strip(),
                    raw_articles
                )

                articles = remove_duplicate_articles(articles)

            st.session_state.articles = articles
            st.session_state.research_query = query.strip()
            st.session_state.summary = ""

            if articles:
                st.success(
                    f"Retrieved {len(raw_articles)} articles. "
                    f"{len(articles)} relevant articles found."
                )
            else:
                st.warning("No relevant news articles found.")

        except Exception as e:
            st.error("Unable to retrieve news articles.")
            st.caption(f"Technical details: {e}")


# --------------------------------------------------
# 6. Display article filters and cards
# --------------------------------------------------

articles = st.session_state.articles

if articles:

    st.divider()
    st.subheader("Retrieved News Articles")

    # Extract available news sources
    sources = sorted({
        (article.get("source") or {}).get("name")
        or "Unknown source"
        for article in articles
    })

    selected_sources = st.multiselect(
    "Filter by News Source",
    options=sources,
    default=sources,
    accept_new_options=True,
    key="selected_news_sources"
    )

    # Apply selected source filters
    filtered_articles = [
        article
        for article in articles
        if (
            (article.get("source") or {}).get("name")
            or "Unknown source"
        ) in selected_sources
    ]

    st.write(
        f"Showing {len(filtered_articles)} of "
        f"{len(articles)} articles."
    )

    # Display articles as individual cards
    for article in filtered_articles:

        title = article.get("title") or "Title unavailable"

        description = (
            article.get("description")
            or "Description unavailable"
        )

        source = (article.get("source") or {}).get("name")
        source = source or "Unknown source"

        published = article.get("publishedAt", "")
        url = article.get("url", "")

        with st.container(border=True):

            st.markdown(f"**{title}**")

            st.caption(
                f"Source: {source} | Published: {published}"
            )

            st.write(description)

            if url:
                st.markdown(f"[Read Original Article]({url})")

        # Download Excel report
    if filtered_articles:

        try:
            excel_file = generate_excel_report(
                filtered_articles
            )

            st.download_button(
                label="📊 Download News Data (Excel)",
                data=excel_file,
                file_name="equity_research_news.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        except Exception as e:
            st.error("Unable to generate Excel report.")
            st.caption(f"Technical details: {e}")


    # --------------------------------------------------
    # 7. Generate AI summary
    # --------------------------------------------------

st.divider()

if st.button("✨ Generate Research Summary"):

    if not filtered_articles:
        st.warning("Select at least one news source.")

    else:
        try:

            with st.spinner("Grouping related news events..."):

                event_groups = group_articles_by_event(
                    filtered_articles
                )

            with st.spinner("Preparing grouped articles..."):

                grouped_summaries = ""

                for index, group in enumerate(
                    event_groups, start=1
                ):

                    grouped_summaries += (
                        f"\n\nEvent {index}: {group['event']}\n"
                    )

                    grouped_summaries += summarize_articles(
                        group["articles"]
                    )

            with st.spinner("Generating AI research summary..."):

                # Create chain using selected Groq model
                selected_chain = get_llm_chain(selected_model)

            # Generate research summary
                summary = selected_chain.invoke({
                "query": st.session_state.research_query,
                "summaries": grouped_summaries
            })

            st.session_state.summary = summary

        except Exception as e:

            st.error("Unable to generate AI summary.")
            st.caption(f"Technical details: {e}")

    # --------------------------------------------------
    # 8. Display AI-generated summary
    # --------------------------------------------------

if st.session_state.summary:
    st.divider()
    st.subheader("📑 AI-Generated News Summary")

    st.markdown(st.session_state.summary)

    # Generate PDF report
    try:
        pdf_file = generate_pdf_report(
            query=st.session_state.research_query,
            summary=st.session_state.summary,
            articles=st.session_state.articles
        )

        st.download_button(
            label="📥 Download Research Report (PDF)",
            data=pdf_file,
            file_name="equity_research_report.pdf",
            mime="application/pdf"
        )

    except Exception as e:
        st.error("Unable to generate PDF report.")
        st.caption(f"Technical details: {e}")


# --------------------------------------------------
# Historical News Analysis
# --------------------------------------------------

st.divider()
st.subheader("📈 Historical News Analysis")

if st.session_state.articles:

    historical_data = analyze_historical_news(
        st.session_state.articles
    )

    st.write(
        f"Total Articles Analyzed: "
        f"{historical_data['total_articles']}"
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**News Coverage by Source**")

        source_data = historical_data["source_distribution"]

        if source_data:
            st.bar_chart(source_data)

    with col2:
        st.markdown("**Daily News Coverage**")

        daily_data = historical_data["daily_distribution"]

        if daily_data:
            st.bar_chart(daily_data)

else:
    st.info("Retrieve news articles to view historical analysis.")



# --------------------------------------------------
# Sentiment Analysis
# --------------------------------------------------

st.divider()
st.subheader("😊 News Sentiment Analysis")

if st.session_state.articles:

    sentiment_data = analyze_sentiment(
        st.session_state.articles
    )

    sentiment_counts = sentiment_data[
        "sentiment_distribution"
    ]

    total = sentiment_data["total_articles"]

    # Sentiment metrics
    col1, col2, col3 = st.columns(3)

    positive = sentiment_counts.get("Positive", 0)
    negative = sentiment_counts.get("Negative", 0)
    neutral = sentiment_counts.get("Neutral", 0)

    with col1:
        st.metric(
            "Positive Articles",
            positive,
            f"{positive / total * 100:.1f}%" if total else "0%"
        )

    with col2:
        st.metric(
            "Negative Articles",
            negative,
            f"{negative / total * 100:.1f}%" if total else "0%"
        )

    with col3:
        st.metric(
            "Neutral Articles",
            neutral,
            f"{neutral / total * 100:.1f}%" if total else "0%"
        )

    # Sentiment chart
    st.markdown("### Sentiment Distribution")

    if sentiment_counts:
        st.bar_chart(sentiment_counts)

    # Article-level sentiment
    st.markdown("### Article-wise Sentiment")

    for item in sentiment_data["results"]:

        st.write(f"**{item['title']}**")

        st.caption(
            f"Sentiment: {item['sentiment']} | "
            f"Polarity: {item['polarity']}"
        )

else:
    st.info("Retrieve news articles to perform sentiment analysis.")

