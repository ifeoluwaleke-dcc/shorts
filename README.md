# Zekkenjun Shorts engine

Code-driven 9:16 YouTube Shorts (1080x1920, 30 fps) for **Zekkenjun Security** (@zekkenjun): first-person Linux-mistake stories with motion graphics, a Kokoro neural voiceover (`am_michael`), a synthesized darksynth bed and synced sound effects. No AI-generated imagery.

```
engine/render.py   drawing helpers, palette, fonts, ffmpeg encoder
engine/fx.py       glitch, camera shake/zoom, scanlines, grain, stamps, keycaps, Term2 terminal, explain() cards
engine/music.py    110 bpm A-minor darksynth generator, risers
engine/kit.py      scene classes (Hook, TermScene, WhyScene, StackScene), VO cache, SFX, auto-centring, render+mix+mux
episodes/eNN_*.py  one file per Short: VO lines + scenes; `python3 episodes/eNN.py stills` previews, no arg renders
setup.sh           deps + voice model
publish_media.sh   push finished MP4s to the public shorts-media repo and print direct URLs for Buffer
```

Outputs go to `build/` (git-ignored): `build/zekkenjun_NN_slug.mp4`.

## Brand rules
- Prompt `dailycrack@zekkenjun:~$`, window title `bash — zekkenjun`; usernames use `dailycrack` (never the game's names); the server shows as `[server]`.
- No level numbers, no game/source names, no CTA scene; the video ends on the lesson. `@zekkenjun` watermark on every frame.
- Passwords always redacted. Real error text only, verbatim.
