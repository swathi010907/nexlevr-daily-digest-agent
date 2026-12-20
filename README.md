# Daily Trends Digest Agent

An agent that reads 5 technology news RSS feeds (The Verge, Ars Technica,
Wired, Hacker News, Engadget), then uses a local AI model (llama3.2 on Ollama) to write a daily
5-bullet digest with source links and social media post ideas for a brand.

## How to run

1. Start Ollama (`ollama serve`)
2. `python main.py`
3. The digest prints in the terminal and is saved to `digest.md`

No extra packages are needed apart from `ollama` (`pip install ollama`).

## How the agent works

1. **Read:** it fetches each of the 5 RSS feeds and takes the top story (title and link).
2. **Think:** for each story, the model writes a one-sentence summary and a post idea for the brand.
3. **Write:** the script assembles the 5 bullets with source links into `digest.md`.

The brand and the feeds can be changed at the top of `main.py`.
