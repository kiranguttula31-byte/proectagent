import re


SUPPORTED_TONES = {"professional", "conversational", "enthusiastic"}


def generate_post(topic: str, tone: str = "professional") -> str:
    topic = topic.strip()
    tone = tone.strip().casefold()
    if not topic:
        raise ValueError("A learning topic is required.")
    if len(topic) > 300:
        raise ValueError("The topic must be 300 characters or fewer.")
    if tone not in SUPPORTED_TONES:
        raise ValueError(f"Tone must be one of: {', '.join(sorted(SUPPORTED_TONES))}.")

    opening = {
        "professional": "A useful concept I explored today:",
        "conversational": "Today I took some time to learn about",
        "enthusiastic": "Excited to share a new thing I learned:",
    }[tone]
    body = (
        f"{opening} {topic}.\n\n"
        "Understanding the fundamentals matters: it helps me make better "
        "engineering decisions and build more reliable solutions.\n\n"
        "I am adding this to my learning journey and looking forward to putting "
        "it into practice."
    )
    tags = _hashtags(topic)
    return f"{body}\n\n{tags}"


def _hashtags(topic: str) -> str:
    words = re.findall(r"[A-Za-z0-9+#]+", topic.casefold())
    aliases = {
        "python": "Python", "java": "Java", "sql": "SQL",
        "dsa": "DataStructures", "backend": "BackendDevelopment",
        "ai": "ArtificialIntelligence", "machine": "MachineLearning",
        "learning": "Learning",
    }
    selected = [aliases[word] for word in words if word in aliases]
    if not selected:
        selected = [word.title() for word in words if len(word) > 2][:2]
    hashtags = list(dict.fromkeys(["Learning", "CareerGrowth", *selected]))
    return " ".join(f"#{tag}" for tag in hashtags[:5])