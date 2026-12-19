
from collections import Counter
from datetime import datetime


def analyze_historical_news(articles):

    if not articles:
        return {
            "total_articles": 0,
            "source_distribution": {},
            "daily_distribution": {}
        }

    sources = []
    dates = []

    for article in articles:

        source = (
            (article.get("source") or {}).get("name")
            or "Unknown source"
        )

        published = article.get("publishedAt")

        sources.append(source)

        if published:
            try:
                published_date = datetime.strptime(
                    published[:10],
                    "%Y-%m-%d"
                ).date()

                dates.append(str(published_date))

            except ValueError:
                continue

    return {
        "total_articles": len(articles),
        "source_distribution": dict(Counter(sources)),
        "daily_distribution": dict(Counter(dates))
    }
