#!/bin/bash
# render.sh 장면.py [f=0,70 | from= to= step=] [spp=] [pct=] [dir=]
# 작업 폴더의 모듈도 불러올 수 있다(이름이 같으면 작업 폴더 것이 먼저). CPU=1 이면 그래픽카드를 쓰지 않는다
# 이미 뽑은 프레임은 건너뛴다(f= 로 지정한 장은 다시 뽑는다). 오류와 진행(@@)만 출력, 전체 기록은 <작업폴더>/log/
set -o pipefail
L="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; s="$1"; shift
D="$(cd "$(dirname "$s")" && (pwd -W 2>/dev/null || pwd))"; b="$(basename "$s")"
export REAL3D_DIR="${REAL3D_DIR:-$D}"; mkdir -p "$REAL3D_DIR/log"
B="${BLENDER:-$(command -v blender || true)}"
if [ -z "$B" ]; then for b_ in /c/Program\ Files/Blender\ Foundation/Blender*/blender.exe /Applications/Blender.app/Contents/MacOS/Blender; do [ -x "$b_" ] && B="$b_"; done; fi
[ -n "$B" ] || { echo "@@ Error Blender를 못 찾았다. BLENDER=실행파일경로 를 앞에 붙여라"; exit 1; }
"$B" -b --factory-startup --python-exit-code 1 \
  --python-expr "import sys;sys.path[:0]=[r'$D',r'$L']" --python "$D/$b" -- "$@" 2>&1 \
  | tee "$REAL3D_DIR/log/${b%.py}.log" | grep --line-buffered -E "^@@|Error|Traceback|line [0-9]+, in|out of memory"
exit ${PIPESTATUS[0]}
