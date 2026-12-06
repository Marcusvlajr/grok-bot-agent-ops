#!/usr/bin/env bash
# Verify that a media file has an audio stream and is not effectively silent.
#
# This is a generalized version of the check the X content team runs before a
# narrated short video is handed to the human in the loop.
#
# Usage:
#   bash scripts/check_audio.sh VIDEO_OR_AUDIO_FILE
#
# Prints ffprobe stream info and ffmpeg volumedetect. Exits 0 only when:
#   - the file can be read
#   - at least one audio stream exists
#   - mean_volume is louder than SILENCE_DB (default: -60 dB)
#
# Environment:
#   SILENCE_DB   Mean-volume ceiling for failure (default: -60)
#   FFPROBE      Path to ffprobe (default: ffprobe)
#   FFMPEG       Path to ffmpeg  (default: ffmpeg)

set -euo pipefail

SILENCE_DB="${SILENCE_DB:--60}"
FFPROBE="${FFPROBE:-ffprobe}"
FFMPEG="${FFMPEG:-ffmpeg}"

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 VIDEO_OR_AUDIO_FILE" >&2
  exit 2
fi

FILE="$1"

if [[ ! -f "$FILE" ]]; then
  echo "error: file not found: $FILE" >&2
  exit 1
fi

if ! command -v "$FFPROBE" >/dev/null 2>&1; then
  echo "error: ffprobe not found" >&2
  exit 1
fi
if ! command -v "$FFMPEG" >/dev/null 2>&1; then
  echo "error: ffmpeg not found" >&2
  exit 1
fi

echo "file: $FILE"
echo
echo "\$ $FFPROBE -show_entries stream=codec_type,codec_name,duration,sample_rate,channels,width,height"
"$FFPROBE" -v error   -show_entries stream=index,codec_type,codec_name,duration,sample_rate,channels,width,height   -of default=nw=1   "$FILE"
echo

AUDIO_STREAMS="$("$FFPROBE" -v error -select_streams a -show_entries stream=index -of csv=p=0 "$FILE" | awk 'NF' | wc -l | tr -d ' ')"
if [[ "$AUDIO_STREAMS" -lt 1 ]]; then
  echo "FAIL: no audio stream" >&2
  exit 1
fi
echo "audio streams: $AUDIO_STREAMS"
echo

# volumedetect writes on stderr
VOLUME_LOG="$(mktemp)"
trap 'rm -f "$VOLUME_LOG"' EXIT

echo "\$ $FFMPEG -af volumedetect"
if ! "$FFMPEG" -nostats -i "$FILE" -af volumedetect -vn -f null - >"$VOLUME_LOG" 2>&1; then
  echo "FAIL: ffmpeg could not read audio from $FILE" >&2
  tail -n 20 "$VOLUME_LOG" >&2
  exit 1
fi

grep -E "Parsed_volumedetect|mean_volume|max_volume|n_samples" "$VOLUME_LOG" || true
echo

MEAN="$(grep -oE 'mean_volume:[[:space:]]*-?[0-9.]+' "$VOLUME_LOG" | awk '{print $2}' | tail -n 1)"
MAX="$(grep -oE 'max_volume:[[:space:]]*-?[0-9.]+' "$VOLUME_LOG" | awk '{print $2}' | tail -n 1)"

if [[ -z "$MEAN" ]]; then
  echo "FAIL: could not parse mean_volume" >&2
  exit 1
fi

echo "mean_volume: ${MEAN} dB"
echo "max_volume: ${MAX:-?} dB"
echo "silence threshold: ${SILENCE_DB} dB"

# awk comparison holds for negative dB values
if awk -v mean="$MEAN" -v limit="$SILENCE_DB" 'BEGIN { exit !(mean <= limit) }'; then
  echo "FAIL: mean_volume ${MEAN} dB is at or below silence threshold ${SILENCE_DB} dB" >&2
  exit 1
fi

echo
echo "PASS: audio present and audible (mean ${MEAN} dB, max ${MAX:-?} dB)"
