"""MINDLAB Week 1: rule-based ELIZA-style chatbot (Python 3.11+, stdlib only)."""
import argparse
import random
import re
import time

PATTERNS = [
    (r"\bi feel (.+)", ["What has been making you feel {0}?", "When do you feel {0} most strongly?"]),
    (r"\bi am (.+)", ["What is it like being {0}?", "How long have you been {0}?"]),
    (r"\bi like (.+)", ["What do you like most about {0}?", "What first made you interested in {0}?"]),
    (r"\bi love (.+)", ["What do you love about {0}?", "How important is {0} to you?"]),
    (r"\bi do not like (.+)", ["What bothers you about {0}?", "Have you always disliked {0}?"]),
    (r"\bi want to (.+)", ["What would help you {0}?", "What makes you want to {0}?"]),
    (r"\bi want (.+)", ["Why do you want {0}?", "How important is {0} to you?"]),
    (r"\bi need (.+)", ["Why do you need {0}?", "What would change if you had {0}?"]),
    (r"\bi cannot (.+)", ["What makes it difficult to {0}?", "Have you tried another way to {0}?"]),
    (r"\bi think (.+)", ["What makes you think {0}?", "How certain are you about {0}?"]),
    (r"\bi have (.+)", ["How do you feel about having {0}?", "Could you tell me more about {0}?"]),
    (r"\bmy (.+) is (.+)", ["How do you feel about your {0} being {1}?", "Has your {0} always been {1}?"]),
    (r"\bbecause (.+)", ["Do you think {0} is the main reason?", "How did you come to that conclusion?"]),
]
TOPICS = {
    "exams": {"exam", "exams", "test", "tests", "midterm", "final"},
    "university": {"university", "college", "class", "lecture", "course"},
    "friends": {"friend", "friends"},
    "family": {"family", "mother", "father", "parents", "sister", "brother"},
    "music": {"music", "song", "songs"},
    "sports": {"sports", "football", "basketball", "exercise"},
    "work": {"work", "job", "office"},
    "travel": {"travel", "trip", "holiday", "vacation"},
    "hobbies": {"hobby", "hobbies", "reading", "painting"},
}
SMALL_TALK = [
    (r"(?:what is|what's) your name|who are you", ["I'm Alex. What would you like to talk about?"]),
    (r"how are you|how is it going|what's up", ["I'm ready to chat. How are you?", "Doing fine, thanks. What's on your mind?"]),
    (r"tell me a joke|make me laugh|joke", ["Why did the computer go to the doctor? It had a virus.", "Why was the maths book sad? It had too many problems."]),
    (r"what do you like|what are your hobbies", ["I enjoy curious questions and puzzles. What do you enjoy?"]),
    (r"what is your favorite colou?r|what's your favorite colou?r", ["Teal is a nice color. What is your favorite?"]),
    (r"i am bored|i am so bored|bored", ["Would you rather travel to the past or the future?", "Would you prefer a puzzle, a joke, or a random question?"]),
    (r"thank you|thanks", ["You're welcome. What else is on your mind?"]),
]
FALLBACKS = [
    "Hmm... tell me more.", "What makes that important to you?",
    "I wonder what you make of that.", "Could you explain that a little more?",
    "What happened next?",
]


def normalize(message):
    """Normalize contractions and punctuation without changing the original input."""
    text = message.lower().strip().replace("’", "'")
    contractions = {"i'm": "i am", "i've": "i have", "i'll": "i will",
                    "don't": "do not", "can't": "cannot", "won't": "will not",
                    "isn't": "is not", "aren't": "are not"}
    for short, full in contractions.items():
        text = re.sub(r"\b" + re.escape(short) + r"\b", full, text)
    return text.strip(" \t\r\n.,!?;:")


def reflect(text):
    """Swap a few pronouns in captured text; this is not full grammar handling."""
    swaps = {"i": "you", "me": "you", "my": "your", "mine": "yours",
             "myself": "yourself", "you": "I", "your": "my", "yours": "mine",
             "yourself": "myself", "am": "are", "are": "am", "was": "were", "were": "was"}
    return re.sub(r"\b[\w']+\b", lambda m: swaps.get(m.group().lower(), m.group()), text)


def new_memory():
    """Memory exists only for the current run of the program."""
    return {"nickname": None, "topics": [], "last_reply": None, "turns": 0}


def choose_response(options, memory):
    choices = [item for item in options if item != memory["last_reply"]]
    reply = random.choice(choices or options)
    memory["last_reply"] = reply
    return reply


def remember_topics(text, memory):
    words = set(re.findall(r"\b\w+\b", text))
    for topic, keywords in TOPICS.items():
        if words.intersection(keywords):
            if topic in memory["topics"]:
                memory["topics"].remove(topic)
            memory["topics"].append(topic)
    memory["topics"] = memory["topics"][-4:]


def get_response(message, memory):
    text = normalize(message)
    if not text:
        return "I didn't catch that. Could you say something?"
    memory["turns"] += 1
    if re.fullmatch(r"hello|hi|hey|good morning|good afternoon|good evening", text):
        return choose_response(["Hello! How is your day going?", "Hi! What is on your mind today?"], memory)
    name = re.fullmatch(r"(?:call me|my name is)\s+([a-z][a-z -]{0,24})", text)
    if name:
        memory["nickname"] = " ".join(p.capitalize() for p in name.group(1).split())
        return f"Nice to meet you, {memory['nickname']}. What would you like to discuss?"
    if text in {"what is my name", "what's my name", "do you remember my name"}:
        return (f"You asked me to call you {memory['nickname']}." if memory["nickname"]
                else "You have not told me a name yet.")
    if text in {"exit", "quit", "bye", "goodbye", "see you"}:
        return "Goodbye! Thanks for the conversation."
    if text in {"what were we talking about", "what did i tell you", "do you remember", "what was my topic"}:
        return ("You mentioned " + ", ".join(memory["topics"]) + "." if memory["topics"]
                else "We have not discussed a specific topic that I can recall.")
    if text in {"tell me more", "go on", "and then what", "why"}:
        if memory["topics"]:
            topic = memory["topics"][-1]
            return choose_response([f"What would you like to explore further about {topic}?",
                                    f"Could you say more about your thoughts on {topic}?"], memory)
        return "What would you like me to ask you about?"
    remember_topics(text, memory)
    for pattern, replies in SMALL_TALK:
        if re.fullmatch(pattern, text):
            return choose_response(replies, memory)
    if text in {"yes", "yeah", "sure", "maybe"}:
        return choose_response(["What makes you say that?", "Could you tell me a little more?"], memory)
    if text in {"no", "not really"}:
        return choose_response(["Fair enough. What would you prefer?", "What makes you feel that way?"], memory)
    for pattern, templates in PATTERNS:
        match = re.fullmatch(pattern, text)
        if match:
            parts = [reflect(group).strip() for group in match.groups()]
            return choose_response([template.format(*parts) for template in templates], memory)
    if message.rstrip().endswith("?"):
        return choose_response(["That is an interesting question. What do you think?",
                                "What made you ask that?", "Why is that question important to you?"], memory)
    if memory["topics"] and random.random() < 0.30:
        topic = memory["topics"][-1]
        return choose_response([f"You mentioned {topic} earlier. Would you like to return to it?",
                                f"Should we talk a little more about {topic}?"], memory)
    return choose_response(FALLBACKS, memory)


def response_delay(reply):
    return min(1.8, random.uniform(0.25, 0.55) + len(reply) / 100)


def run_chat(fast=False):
    memory = new_memory()
    print("Alex: Hello! How is your day going?")
    print("(Type 'bye', 'quit', or 'exit' to end the conversation.)")
    while True:
        try:
            message = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nAlex: Goodbye!")
            break
        if normalize(message) in {"bye", "goodbye", "exit", "quit", "see you"}:
            print("Alex: Goodbye! Thanks for the conversation.")
            break
        reply = get_response(message, memory)
        if not fast:
            time.sleep(response_delay(reply))
        print("Alex:", reply)


def main():
    parser = argparse.ArgumentParser(description="Run the MINDLAB ELIZA-style chatbot.")
    parser.add_argument("--fast", action="store_true", help="Disable response pauses for testing.")
    parser.add_argument("--seed", type=int, default=None, help="Optional random seed for repeatable tests.")
    args = parser.parse_args()
    if args.seed is not None:
        random.seed(args.seed)
    run_chat(fast=args.fast)


if __name__ == "__main__":
    main()
