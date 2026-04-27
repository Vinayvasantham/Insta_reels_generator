import feedparser
import ollama

TOPICS = ["artificial intelligence", "tech news", "crypto"]

def fetch_top_story(topic):
    url = f"https://news.google.com/rss/search?q={topic.replace(' ','+')}&hl=en-IN&gl=IN"
    feed = feedparser.parse(url)
    if feed.entries:
        entry = feed.entries[0]
        return {"title": entry.title, "summary": entry.get("summary", "")}
    return None

def generate_reel_script(story):
    prompt = f"""You are an Instagram Reel scriptwriter.
Story: {story['title']}
Details: {story['summary']}

Write a 30-second Reel script with:
1. A strong hook (first 3 seconds)
2. Three key facts
3. A call to action ("Follow for daily tech news")

Keep it under 120 words. Conversational tone."""
    
    response = ollama.chat(model='llama3.1',
        messages=[{'role': 'user', 'content': prompt}])
    return response['message']['content']

if __name__ == "__main__":
    for topic in TOPICS:
        story = fetch_top_story(topic)
        if story:
            print(f"Story: {story['title']}")
            script = generate_reel_script(story)
            print(f"Script:\n{script}\n")
            with open(f"script_{topic.replace(' ','_')}.txt", "w") as f:
                f.write(script)
