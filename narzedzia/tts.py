"""ElevenLabs text-to-speech: python3 tts.py <voice_id> <model_id> <text_file> <out.mp3>
Reads the API key from .elevenlabs_key next to this script; never prints it."""
import json, os, sys, urllib.request, urllib.error

here = os.path.dirname(os.path.abspath(__file__))
key = open(os.path.join(here, '.elevenlabs_key')).read().strip()
voice, model, text_file, out = sys.argv[1:5]
stab = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
style = float(sys.argv[6]) if len(sys.argv) > 6 else 0.15
text = open(text_file, encoding='utf-8').read().strip()

body = json.dumps({
    'text': text,
    'model_id': model,
    'language_code': 'pl',
    'voice_settings': {'stability': stab, 'similarity_boost': 0.75, 'style': style, 'use_speaker_boost': True},
}).encode()
req = urllib.request.Request(
    f'https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128',
    data=body, method='POST',
    headers={'xi-api-key': key, 'Content-Type': 'application/json', 'Accept': 'audio/mpeg'})
try:
    with urllib.request.urlopen(req, timeout=300) as r:
        data = r.read()
        cost = r.headers.get('character-cost') or r.headers.get('x-character-count')
    open(out, 'wb').write(data)
    print('ok', out, len(data), 'bytes', 'chars:', len(text), 'cost header:', cost)
except urllib.error.HTTPError as e:
    print('HTTP', e.code, e.read().decode('utf-8', 'replace')[:500])
    sys.exit(1)
