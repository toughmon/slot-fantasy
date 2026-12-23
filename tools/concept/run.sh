#!/bin/zsh
# 모델 만들기: run.sh <스크립트> <출력 폴더> <이름...>
cd ${0:h} && uv run -q --with numpy --with scipy --with scikit-image --with trimesh python $1.py ${@:2}
