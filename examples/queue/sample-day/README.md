# Sample queue day

This folder shows the shape of one job-post package after the CEO check, with secrets removed.

- `vaga-0830.md` — final text, source notes, and what was verified.
- `prova/check.json` — the link-check record, with `<JOB_ID>` and `<REFERRAL_CODE>` placeholders.

In the private queue, the same folder also holds the art, the official-page screenshot, the 19:00 Article, the narration script, the video, and `19h-prova-audio.txt` (the `ffprobe` / `volumedetect` transcript). Those binaries and private paths are not part of this public snapshot.

To run the live checkers against public URLs (not the placeholder example):

```bash
python3 scripts/check_links.py \
  'https://example.com/apply?utm_source=referral&utm_medium=share' \
  --require utm_source,utm_medium

bash scripts/check_audio.sh examples/fixtures/test-tone.wav
```
