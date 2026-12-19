
from textblob import TextBlob
from collections import Counter


def analyze_sentiment(articles):

    results = []

    for article in articles:

        title = article.get("title") or ""
        description = article.get("description") or ""

        text = f"{title}. {description}"

        polarity = TextBlob(text).sentiment.polarity

        if polarity > 0.1:
            sentiment = "Positive"

        elif polarity < -0.1:
            sentiment = "Negative"

        else:
            sentiment = "Neutral"

        results.append({
            "title": title,
            "sentiment": sentiment,
            "polarity": round(polarity, 3)
        })

    sentiment_counts = Counter(
        item["sentiment"] for item in results
    )

    return {
        "results": results,
        "sentiment_distribution": dict(sentiment_counts),
        "total_articles": len(results)
    }
