# Ai-Automation

AI video tooling:

- **hyperframes/** – [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) (submodule): HTML-based video creation.
- **rea-video/** – [JuneYaooo/rea-video](https://github.com/JuneYaooo/rea-video) (submodule): reverse-engineer / break down a video, plan a remake.
- **.claude/skills/** – Claude Code skills from both projects (`/hyperframes`, `/rea-video`, `/reverse-any-video`, …).

## Setup

Requires ffmpeg, Node 22+, Python 3.10+.

```bash
git submodule update --init --depth 1
pip install -e "./rea-video[ocr,asr]"   # rea-video CLI
npm install -g hyperframes             # hyperframes CLI
```

Check: `rea-video --help`, `hyperframes --version`.
