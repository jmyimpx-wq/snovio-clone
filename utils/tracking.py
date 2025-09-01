"""
MVP tracking notes:
- Real open tracking requires serving a pixel URL (e.g., /px/<id>.png) from your backend and logging hits.
- Real click tracking wraps links like https://yourdomain.com/r/<id>, logs, then 302 redirects.
This Streamlit-only demo omits backend routes. Use FastAPI or Flask for production tracking.
"""
def make_tracking_pixel_url(message_id: str) -> str:
    # Placeholder. Replace with your own backend route.
    return f"https://YOUR-BACKEND/px/{message_id}.png"

def make_click_redirect(url: str, message_id: str) -> str:
    # Placeholder. Replace with your own backend route.
    return f"https://YOUR-BACKEND/r/{message_id}?to={url}"
