import urllib.request
import xml.etree.ElementTree as ET
from datetime import date

import ollama

MODEL = "llama3.2"
BRAND = "a consumer electronics and gadgets brand"

# Industry: Technology. 5 RSS feeds.
FEEDS = {
    "The Verge": "https://www.theverge.com/rss/index.xml",
    "Ars Technica": "https://feeds.arstechnica.com/arstechnica/index",
    "Wired": "https://www.wired.com/feed/rss",
    "Hacker News": "https://hnrss.org/frontpage",
    "Engadget": "https://www.engadget.com/rss.xml",
}

# Used only if one of the feeds above fails, so we still get 5 stories.
BACKUP_FEEDS = {
    "MIT Technology Review": "https://www.technologyreview.com/feed/",
    "CNET": "https://www.cnet.com/rss/news/",
    "Gizmodo": "https://gizmodo.com/rss",
}


def strip_ns(tag):
    return tag.split("}")[-1]


def parse_feed(xml_bytes):
    """Return the first story (title, link) from an RSS or Atom feed."""
    root = ET.fromstring(xml_bytes)
    for item in root.iter():
        if strip_ns(item.tag) not in ("item", "entry"):
            continue
        title, link = "", ""
        for child in item:
            name = strip_ns(child.tag)
            if name == "title":
                title = (child.text or "").strip()
            elif name == "link":
                link = (child.text or "").strip() or child.get("href", "")
        if title and link:
            return title, link
    return None


def fetch_top_story(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=15) as response:
        return parse_feed(response.read())


def ask_model(title):
    prompt = (
        f"News headline: {title}\n"
        f"We run social media for {BRAND}.\n"
        "Reply in exactly two lines:\n"
        "Summary: <one short sentence about this news>\n"
        "Post idea: <one short social media post idea for the brand>"
    )
    reply = ollama.chat(model=MODEL, messages=[{"role": "user", "content": prompt}])
    return reply.message.content.strip()


def main():
    try:
        ollama.list()
    except Exception:
        print("Ollama is not running. Open a new Command Prompt, run: ollama serve")
        return

    lines = [f"# Daily Tech Digest - {date.today():%d %b %Y}", ""]
    count = 0
    for source, url in {**FEEDS, **BACKUP_FEEDS}.items():
        if count == 5:
            break
        try:
            story = fetch_top_story(url)
        except Exception as error:
            print(f"Skipping {source}: {error}")
            continue
        if not story:
            print(f"Skipping {source}: no stories found")
            continue
        title, link = story
        count += 1
        print(f"Reading {source}...")
        lines.append(f"{count}. **{title}** ({source})")
        for text in ask_model(title).splitlines():
            text = text.strip()
            if text.lower().startswith(("summary:", "post idea:")):
                lines.append(f"   - {text}")
        lines.append(f"   - Source: {link}")
        lines.append("")

    digest = "\n".join(lines)
    print("\n" + digest)
    with open("digest.md", "w", encoding="utf-8") as file:
        file.write(digest)
    print("Saved to digest.md")


if __name__ == "__main__":
    main()
