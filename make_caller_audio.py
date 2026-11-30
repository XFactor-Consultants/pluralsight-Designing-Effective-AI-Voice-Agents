"""Generate the caller's voice for every demo with OpenAI text-to-speech.

Run once:  python make_caller_audio.py
Writes static/caller/*.pcm (24 kHz, 16-bit mono) and static/caller/manifest.json.
"""
import json
import random
from array import array
from pathlib import Path

from openai import OpenAI  # installed with openai-agents

from caller_lines import LINES

VOICE = "coral"  # clearly different from the agent's voice ("ash")
OUT = Path(__file__).parent / "static" / "caller"
client = OpenAI()


def degrade(pcm: bytes) -> bytes:
    """Muffle, quiet, and add hiss, like a bad phone line."""
    samples = array("h", pcm)
    out, prev = array("h"), 0
    for s in samples:
        prev = (prev * 3 + s) // 4  # simple low-pass filter
        noisy = int(prev * 0.35) + random.randint(-900, 900)
        out.append(max(-32768, min(32767, noisy)))
    return out.tobytes()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = []
    for group, lines in LINES.items():
        for i, line in enumerate(lines, start=1):
            line = line if isinstance(line, dict) else {"text": line}
            line_id = f"{group}-{i}"
            audio = client.audio.speech.create(
                model="gpt-4o-mini-tts",
                voice=VOICE,
                input=line["text"],
                instructions=line.get("style", "A regular customer on a phone call."),
                response_format="pcm",
            ).read()
            if line.get("degrade"):
                audio = degrade(audio)
            (OUT / f"{line_id}.pcm").write_bytes(audio)
            manifest.append({"id": line_id, "group": group, "text": line["text"]})
            print(f"{line_id}: {line['text']}")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
