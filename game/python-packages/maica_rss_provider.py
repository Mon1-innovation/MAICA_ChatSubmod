import re

try:
    import feedparser
except (ImportError, SyntaxError):
    import feedparser2.feedparser as feedparser

feed_url = 'https://forum.monika.love/rss/d/3954'
html_tag_re = re.compile(r'<[^>]+>')


def set_ua(ver):
    feedparser.USER_AGENT = "MAICA_Blessland/{}".format(ver)


def remove_html_tags(text):
    return html_tag_re.sub('', text)


def get_log():
    # feedparser can report network errors as an empty feed. Leave the
    # localized fallback and the link to the forum to the Ren'Py screen.
    feed = feedparser.parse(feed_url)
    data = {"title": "", "content": [], "version": 0}
    for item in feed.entries:
        summary = remove_html_tags(item.get("summary") or "").strip()
        if not summary:
            continue
        data["content"].append(summary)
        data["title"] = item.get("title") or data["title"]
        try:
            version = int((item.get("link") or "").rstrip("/").split("/")[-1])
        except ValueError:
            continue
        data["version"] = max(data["version"], version)
    return data
