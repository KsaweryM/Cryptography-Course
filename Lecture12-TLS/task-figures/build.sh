#!/bin/sh
# Rebuilds the figures of the Lecture 12 tasks.
#   ./build.sh          all figures
#   ./build.sh 2 3      only task2.tex and task3.tex
# taskN.tex -> build/taskN.pdf (pdflatex) -> ../TaskN/figure.svg (pdftocairo, then post.py).
# A PNG preview of every figure goes to build/ (to look at it, not for git).
set -e
cd "$(dirname "$0")"
mkdir -p build
if [ $# -eq 0 ]; then
  set -- $(ls task*.tex | sed 's/^task\([0-9]*\)\.tex$/\1/' | sort -n)
fi
for n in "$@"; do
  f=task$n.tex
  [ -f "$f" ] || continue
  pdflatex -interaction=nonstopmode -halt-on-error -output-directory=build "$f" > build/task$n.out \
    || { tail -30 build/task$n.log; exit 1; }
  pdftocairo -svg build/task$n.pdf ../Task$n/figure.svg
  python3 post.py ../Task$n/figure.svg
  pdftoppm -png -r 80 -singlefile build/task$n.pdf build/task$n
  echo "$f -> ../Task$n/figure.svg"
done
