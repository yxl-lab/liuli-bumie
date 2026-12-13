"""Validate the delivery using only the Python standard library."""

from pathlib import Path
import csv, hashlib, wave

root = Path(__file__).resolve().parent


def table(name):
    with (root / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def seconds(s):
    h, m, f = s.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(f)


def letters(s):
    return "".join(c for c in s if c.isalnum())


lines = table("lines.tsv")
timeline = table("timeline.tsv")
assert len(lines) == len(timeline) == 10
with wave.open(str(root / "narration.wav"), "rb") as w:
    assert (w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()) == (
        48000,
        1,
        2,
        7200000,
    )
    audio = w.readframes(w.getnframes())
last = 0
for row, line in zip(timeline, lines, strict=True):
    assert row["cue"] == line["cue"] and row["text"] == line["text"]
    a, b = float(row["in_s"]), float(row["out_s"])
    assert float(line["start"]) == a < b <= float(line["deadline"])
    assert a >= last
    assert not any(audio[2 * round(48000 * last) : 2 * round(48000 * a)])
    assert any(audio[2 * round(48000 * a) : 2 * round(48000 * b)])
    assert (root / "takes" / (row["cue"] + ".wav")).is_file()
    last = b
assert not any(audio[2 * round(48000 * last) :])
captions = (root / "narration.srt").read_text(encoding="utf-8").strip().split("\n\n")
last = 0
phrases = []
starts = set()
ends = set()
for i, subtitle in enumerate(captions, 1):
    idx, ts, utterance = subtitle.splitlines()
    a, b = map(seconds, ts.split(" --> "))
    assert int(idx) == i and last <= a < b <= 150 and utterance.strip()
    starts.add(round(a, 3))
    ends.add(round(b, 3))
    assert len(utterance)<=17 and b-a>=1
    assert abs(a*24-round(a*24))<=.0121 and abs(b*24-round(b*24))<=.0121
    phrases.append(utterance)
    last = b
for row in timeline:
    assert round(round((float(row["in_s"])-2/24)*24)/24,3) in starts
    assert round(round((float(row["out_s"])+6/24)*24)/24,3) in ends
assert letters("".join(r["text"] for r in lines)) == letters("".join(phrases))
print(
    f"OK: 150 s / 48 kHz PCM16 mono, {len(lines)} takes and {len(captions)} subtitle entries"
)
print("SHA-256", hashlib.sha256((root / "narration.wav").read_bytes()).hexdigest())
