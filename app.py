import os
import json
import random
import requests
from flask import Flask, render_template, request, session, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = "supersecretkey"  # Change in production

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# ----------------------------
# Helper function to call OpenRouter
# ----------------------------
def call_openrouter(model, messages):
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": model,
            "messages": messages
        }
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]

# ----------------------------
# Start new game
# ----------------------------
@app.route("/")
def index():

    # Step 1: Choose a random theme
    theme_choice = random.choice(["first_love", "long_distance", "grateful_child"])

    # Step 2: Define prompts for each theme
    prompts = {
        "first_love": """You are a writer crafting short, heartfelt letters.
    Write exactly 5 sentences forming a touching first love confession.
    The letter should show nervousness but sincere romantic feelings.
    Make it emotionally authentic, without overcomplicated words or cliches.
    Return only the letter text - no numbering, no extra commentary.""",

        "long_distance": """You are a writer crafting short, heartfelt letters.
    Write exactly 5 sentences forming a bittersweet long-distance goodbye.
    The letter should show both pain and care for the other person.
    Make it emotionally authentic, without overcomplicated words or cliches.
    Return only the letter text - no numbering, no extra commentary.""",

        "grateful_child": """You are a writer crafting short, heartfelt letters.
    Write exactly 5 sentences forming a letter from a grateful child to their parent.
    The letter should show mature appreciation for parental sacrifices.
    Make it emotionally authentic, without overcomplicated words or cliches.
    Return only the letter text - no numbering, no extra commentary."""
    }

    # Step 3: Build prompt
    letter_prompt = [{"role": "system", "content": prompts[theme_choice]}]
    letter_raw = call_openrouter("openai/gpt-oss-20b", letter_prompt)

    # Step 4: Split into sentences
    sentences = [s.strip() for s in letter_raw.replace("\n", " ").split('.') if s.strip()]
    if len(sentences) > 5:
        sentences = sentences[:5]  # Safety

    # Store original and shuffled in session
    original_sentences = sentences.copy()
    shuffled_sentences = sentences.copy()
    random.shuffle(shuffled_sentences)

    session["original_sentences"] = original_sentences
    session["shuffled_sentences"] = shuffled_sentences

    return render_template("index.html", shuffled_sentences=shuffled_sentences)

# ----------------------------
# Handle guess from player
# ----------------------------
@app.route("/submit", methods=["POST"])
def submit():
    player_order = request.json.get("sentences", [])
    original = session.get("original_sentences", [])

    correct = (player_order == original)

    return jsonify({
        "correct": correct,
        "original": original
    })

if __name__ == "__main__":
    app.run(debug=True)
