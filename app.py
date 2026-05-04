from flask import Flask, request, jsonify, send_from_directory, Response
from flask_cors import CORS
import anthropic
import json
import os
from dotenv import load_dotenv
from owl_builder import build_ontology

load_dotenv()

app = Flask(__name__, static_folder='static')
CORS(app)

client = anthropic.Anthropic()

SYSTEM_PROMPT = """You are a cognitive linguistics analyst trained in Lakoff & Narayanan's Neural Theory of Language (The Neural Mind, 2025). 
Your task is to analyze song lyrics through the lens of embodied cognition and cognitive semantics.

For any lyrics provided, you will:
1. Detect the overall emotional valence (positive/negative/mixed) and specific emotions
2. Identify which PRIMARY EMBODIED SCHEMAS are activated (choose from: CONTAINER, PATH, FORCE, UP-DOWN, SOURCE-PATH-GOAL, CONTACT, BALANCE, CENTER-PERIPHERY, LINK, NEAR-FAR, PART-WHOLE, FRONT-BACK)
3. Identify CONCEPTUAL FRAMES activated by the lyrics (e.g., JOURNEY, STRUGGLE, HOME, LOSS, CELEBRATION, WAR, LOVE-AS-CONTAINER, etc.)
4. Identify CONCEPTUAL METAPHORS at work (e.g., LOVE IS A JOURNEY, SADNESS IS DOWN, ANGER IS FIRE, LIFE IS A BATTLE)
5. Explain HOW these embodied schemas GROUND the emotional meaning
6. Give an overall "valence score" from -1.0 (most negative) to +1.0 (most positive)
7. Give an "arousal score" from 0.0 (calm) to 1.0 (highly activated/energetic)

Respond ONLY with a valid JSON object, no markdown, no preamble, exactly this structure:
{
  "song_summary": "1-2 sentence poetic summary of what the song is about emotionally",
  "valence_score": 0.0,
  "arousal_score": 0.0,
  "primary_emotion": "string",
  "secondary_emotions": ["list", "of", "emotions"],
  "embodied_schemas": [
    {
      "schema": "SCHEMA NAME",
      "evidence": "specific lyric or phrase that activates it",
      "emotional_role": "how this schema contributes to the emotional meaning"
    }
  ],
  "conceptual_frames": [
    {
      "frame": "FRAME NAME",
      "description": "what this frame structures in the song",
      "key_roles": ["role1", "role2"]
    }
  ],
  "conceptual_metaphors": [
    {
      "metaphor": "X IS Y",
      "examples": ["lyric example 1", "lyric example 2"],
      "grounding": "how the physical source domain grounds the abstract target domain"
    }
  ],
  "embodied_grounding_analysis": "2-3 sentences explaining HOW the body-based schemas produce the emotional experience",
  "ai_implications": "1-2 sentences on what this analysis reveals about the limits of non-embodied AI for understanding meaning"
}"""


@app.route('/')
def index():
    return send_from_directory('static', 'index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    lyrics = data.get('lyrics', '').strip()
    song_title = data.get('song_title', 'Unknown Song')
    artist = data.get('artist', 'Unknown Artist')

    if not lyrics:
        return jsonify({'error': 'No lyrics provided'}), 400

    if len(lyrics) > 5000:
        return jsonify({'error': 'Lyrics too long (max 5000 characters)'}), 400

    user_message = f"""Please analyze the following song lyrics through the lens of embodied cognition and cognitive semantics.

Song: "{song_title}" by {artist}

LYRICS:
{lyrics}

Provide the full cognitive-semantic analysis as specified."""

    try:
        response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=2000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}]
        )

        raw = response.content[0].text.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        result = json.loads(raw)
        result['song_title'] = song_title
        result['artist'] = artist
        return jsonify(result)

    except json.JSONDecodeError as e:
        return jsonify({'error': f'Failed to parse analysis: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/export-owl', methods=['POST'])
def export_owl():
    analysis = request.get_json()
    if not analysis:
        return jsonify({'error': 'No analysis data provided'}), 400
    try:
        turtle = build_ontology(analysis)
        song_slug = analysis.get('song_title', 'song').lower().replace(' ', '_')
        filename = f"neural_grooves_{song_slug}.ttl"
        return Response(
            turtle,
            mimetype='text/turtle',
            headers={'Content-Disposition': f'attachment; filename="{filename}"'}
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)