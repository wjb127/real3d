# real3d

A Claude Code skill that makes photoreal 3D shots and short films with code.
Claude writes each scene in Python, Blender Cycles renders it, and a small finishing script adds fog, film grain, color and titles.

[![One Night of Snow](media/one-night.webp)](media/one-night.mp4)

**One Night of Snow** (15 s, click for the video with sound). Written by Claude Opus 5.6 with this skill. Every frame is a 3D render: no image or video generation, no stock footage. The four scene files are in [`examples/one-night`](examples/one-night).

[한국어](#한국어)

## What it does

- Scene parts you can call: ocean, HDRI sky, palms, glass, villa, yacht, log cabin, settled and falling snow, snowy firs, lamp flames, steam, chimney smoke
- Downloads CC0 models, textures and skies from [Poly Haven](https://polyhaven.com)
- Renders resume where they stopped
- Finishing without re-rendering: distance fog, bloom, grain, titles, loudness

One quick test frame from each of the eight bundled scenes shown here (one-night has two more), all in [`examples`](examples):

![Example scenes](media/examples.jpg)

## What made shots look real

These came from one person ranking four films made from the same brief, with the names hidden. It is one opinion, not a benchmark.

1. **Irregularity, with a reason.** Even snow on a roof reads as fake at once. Wind thins one side, snow slides off the eaves, patches melt. Bumps spread evenly also look like a pattern, so mix calm and rough areas.
2. **One object worth a close look.** A flowered porcelain lamp did more than any effect.
3. **Shallow focus.** When everything is sharp, it looks like a game.
4. **Two light colors from visible sources.** Blue outside, warm lamp inside.
5. **Air.** Distance fog, motion blur, film grain.
6. **Keep fire small.** A big fire looks more fake the longer you watch it.

## Install

You need [Blender](https://www.blender.org/download/) 5.1, ffmpeg, Python 3.10+ with [uv](https://docs.astral.sh/uv/), and Bash (Git Bash on Windows).

```bash
git clone https://github.com/wjb127/real3d ~/.claude/skills/real3d
cd ~/.claude/skills/real3d
uv venv .venv && uv pip install -p .venv -r requirements.txt
```

Then ask Claude Code for a scene, for example: `/real3d a lighthouse in a storm at dusk, 10 seconds`

If Blender is not found, set `BLENDER=/path/to/blender`.

## Render the example yourself

```bash
S=~/.claude/skills/real3d; P=$S/.venv/Scripts/python   # macOS, Linux: $S/.venv/bin/python
cp -r $S/examples/one-night ~/one-night && cd ~/one-night
$P $S/scripts/fetch.py $(cat assets.txt)
$S/scripts/render.sh snow_lantern.py f=42 pct=50 spp=32 dir=test   # one quick frame, kept out of the final folder
for s in snow_cabin snow_window snow_lantern snow_dawn; do $S/scripts/render.sh $s.py spp=48; done
$P $S/scripts/post.py film.json
```

The four scenes took about 16 minutes to render on an RTX 4070 SUPER (360 frames, 1920x804).

## Limits

- Tested only on Windows 11 with Blender 5.1 and an RTX 4070 SUPER. macOS and Linux paths are written but untested, and the finishing script needs OpenGL 4.3, which macOS does not have.
- No people, animals or hands.
- Music and sound effects are not included. The demo's soundtrack uses recordings whose license does not allow sharing the files.
- `SKILL.md` and code comments are in Korean. Claude follows them in any language.

## License

Code: MIT. Poly Haven assets: CC0, downloaded on demand, not included here.

---

## 한국어

Claude Code에서 실사풍 3D 장면과 짧은 영상을 코드로 만드는 스킬이야. Claude가 장면을 파이썬으로 쓰면 Blender가 렌더하고, 마무리 스크립트가 안개, 필름 입자, 색, 제목을 입혀.

위 영상은 Claude Opus 5.6이 이 스킬로 만들었어. 전부 3D 렌더고, 생성 AI 이미지나 스톡 영상은 쓰지 않았어.

**진짜처럼 보이게 한 것**: 이유 있는 불규칙함, 가까이 볼 만한 물건 하나, 얕은 초점, 두 가지 색의 빛, 공기, 작은 불. 같은 의뢰로 만든 4편을 한 사람이 이름을 가리고 본 평가에서 나왔어. 한 사람 의견이라 성능 비교표로 보면 안 돼.

설치는 위 Install 그대로 하고, Claude Code에 `/real3d 눈 오는 산장 10초 영상`처럼 말하면 돼. Windows 11, Blender 5.1, RTX 4070 SUPER에서만 확인했어.
