# Urdu Caption Tap

A free, local-first editor for timing Urdu narration and Roman Urdu captions. No upload, accounts, telemetry, or music. Open the GitHub Pages app once online before using it offline.

1. Choose the final untrimmed MP3 or PCM WAV (M4A works when your browser decodes it).
2. Paste or import UTF-8 scripts, one matching phrase per line. Insert or remove line breaks in either box to split or merge phrases. Counts must match; word counts can differ.
3. Play the recording, then tap at each highlighted word's onset. Options include skip, undo, phrase replay, a manual phrase end and an optional Roman word pass. By default Roman Urdu is timed by phrase.
4. Select a word to loop it. Scrub and set either edge at the playhead, or nudge by 20 ms. Inferred ends use the following timed word or phrase boundary; skipped words have null bounds. Fix missing or overlapping ranges before export.
5. Download the timing JSON. Options also offers two-line bilingual SRT and a re-editable draft. Draft text and timing marks are stored in this browser; reopen with the original recording, which is never saved in the draft. Size plus rounded duration is only a quick identity check, not a content hash.

## Render pipeline

The schema is in `schema/timing.schema.json`. Times are integer milliseconds relative to the first sample of the untrimmed recording. The Python adapter is stdlib-only. From this repo's root:

`python3 tools/render-adapter/uct_to_timeline.py captions.uct.json`

This prints the `captions` array shape used by the existing `render.py`: start/end in seconds and combined ASS text. To replace only captions in a separate timeline copy, pass `--timeline path/to/timeline.json > timeline.uf.json`. On a runner, use the resulting copy as the input timeline; do not redirect onto your only template. The old one-style renderer will still need separate Urdu/Roman ASS styles to reproduce the bilingual typography.

For the bilingual December 7 Waqt workflow, validate with `uct_to_timeline.validate()` then iterate over the validated `phrases` in place of the transcript-weight/silence caption timing loop. For each phrase, convert start/end to seconds and emit two ASS Dialogue events at those same bounds, with the existing Urdu (or Gold) and Roman styles. Keep the existing short transition only if desired and preserve the complex shaping flag. Keep any intro cards, scene cuts, and sound settings separate. The app does not change or run that workflow.

## Fixtures and font

`synthetic-silent.wav` is generated mono PCM silence, not narration. `fixtures/urdu.txt` and `fixtures/roman.txt` are short sample lines. The vendored Noto Nastaliq Urdu font is under the SIL OFL in `OFL.txt`. The renderer's Waqt workflow uses the same Google Fonts upstream font path.
