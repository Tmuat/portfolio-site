"""
Mock Reviews System for Flask Portfolio Template.

This module provides a mock reviews system demonstrating Flask-Caching patterns.

TO INTEGRATE REAL REVIEWS:
1. Replace MOCK_REVIEWS with your actual review source (Google Places API, Yelp, etc.)
2. Add API credentials to config.py
3. Implement fetch_reviews_from_api() function
4. Update get_cached_reviews() to use real API

TO REMOVE THIS FEATURE:
1. Delete this file (app/reviews.py)
2. Remove reviews section from templates/index.html
3. Remove import and usage from app/routes.py
4. Remove Flask-Caching from requirements.txt (if not used elsewhere)
"""

from typing import Any

from flask import current_app

# Mock reviews data for demonstration
# Replace this with real reviews from your API
MOCK_REVIEWS = [
    {
        "author_name": "Sarah Johnson",
        "author_photo": "",
        "rating": 5,
        "text": "Excellent service! Very professional and thorough. They completed the work quickly and left everything spotless. Highly recommend!",
        "relative_time": "2 months ago",
        "time": "",
    },
    {
        "author_name": "Mike Peters",
        "author_photo": "",
        "rating": 5,
        "text": "Fantastic job! Very friendly, arrived on time, and the price was very reasonable. Will definitely use again.",
        "relative_time": "3 months ago",
        "time": "",
    },
    {
        "author_name": "Emma Wilson",
        "author_photo": "",
        "rating": 5,
        "text": "Great work! Everything was handled efficiently and professionally. Very pleased with the service.",
        "relative_time": "4 months ago",
        "time": "",
    },
    {
        "author_name": "David Thompson",
        "author_photo": "",
        "rating": 5,
        "text": "Outstanding service from start to finish. Quick response, fair pricing, and excellent quality of work. Couldn't be happier!",
        "relative_time": "1 month ago",
        "time": "",
    },
    {
        "author_name": "Rachel Martinez",
        "author_photo": "",
        "rating": 4,
        "text": "Very good service. Professional and efficient. Would recommend to others.",
        "relative_time": "5 months ago",
        "time": "",
    },
    {
        "author_name": "James Anderson",
        "author_photo": "",
        "rating": 5,
        "text": "Brilliant! They did exactly what they said they would, on time and on budget. No hidden fees or surprises. Will use them again.",
        "relative_time": "2 weeks ago",
        "time": "",
    },
    {
        "author_name": "Lisa Brown",
        "author_photo": "",
        "rating": 5,
        "text": "Extremely satisfied with the work done. Very polite and professional. The quality exceeded my expectations!",
        "relative_time": "6 months ago",
        "time": "",
    },
    {
        "author_name": "Robert Taylor",
        "author_photo": "",
        "rating": 4,
        "text": "Good service at a fair price. They were prompt and did a thorough job. Would use again.",
        "relative_time": "3 weeks ago",
        "time": "",
    },
    {
        "author_name": "Jennifer Lee",
        "author_photo": "",
        "rating": 5,
        "text": "Amazing service! They went above and beyond what was expected. So glad I found them. Highly recommend!",
        "relative_time": "1 week ago",
        "time": "",
    },
    {
        "author_name": "Chris Murphy",
        "author_photo": "",
        "rating": 5,
        "text": "Superb work! Arrived on time, very courteous, and completed everything to a high standard. 10/10!",
        "relative_time": "7 months ago",
        "time": "",
    },
    {
        "author_name": "Amanda Garcia",
        "author_photo": "",
        "rating": 4,
        "text": "Very happy with the service. They were professional and efficient. Good value for money.",
        "relative_time": "4 weeks ago",
        "time": "",
    },
    {
        "author_name": "Daniel White",
        "author_photo": "",
        "rating": 5,
        "text": "First class service! They were friendly, professional, and did an excellent job. Can't fault them at all.",
        "relative_time": "2 months ago",
        "time": "",
    },
]


def get_cached_reviews() -> dict[str, Any]:
    """
    Get reviews with caching.

    This function demonstrates Flask-Caching by caching mock review data.
    The cache expires after 1 week (604800 seconds).

    Returns:
        Dictionary with reviews, rating, and user_ratings_total.
        Currently returns mock data for demonstration purposes.
    """
    from app import cache

    # Try to get from cache first
    cached_data = cache.get("reviews_data")

    if cached_data is not None:
        current_app.logger.info("AI_REVIEWS_CACHE_HIT: Returning cached reviews")
        return cached_data

    # Cache miss - prepare mock data
    current_app.logger.info("AI_REVIEWS_CACHE_MISS: Preparing mock reviews data")

    mock_data = {
        "reviews": MOCK_REVIEWS,
        "rating": 4.9,  # Average rating
        "user_ratings_total": len(MOCK_REVIEWS),
    }

    # Cache for 1 week (604800 seconds / 7 days)
    cache.set("reviews_data", mock_data, timeout=604800)

    current_app.logger.info(
        f"AI_REVIEWS_MOCK_DATA: Using mock reviews "
        f"| review_count={len(MOCK_REVIEWS)} "
        f"| average_rating={mock_data['rating']}"
    )

    return mock_data
