#!/bin/bash
# large_files.sh: the files that are too large for the history of this repository.
#
# The raw runs of the experiments (experiments/results/*.json, 1.3 GB) and the
# packaged editions under docs/management (*.zip, 320 MB) are on no branch, so
# a clone does not fetch them. They are in the same repository on GitHub, on a
# ref of their own: refs/data/large-files.
#
#     bash experiments/large_files.sh load     # fetch them, and put each file where it belongs
#     bash experiments/large_files.sh save     # after new runs: add what is new, and push the ref
#
# save never takes a file out of the ref: one that was deleted here stays there.
set -e
REF=refs/data/large-files
cd "$(git rev-parse --show-toplevel)"

case "${1:-}" in
load)
    git fetch origin "+$REF:$REF"
    git archive "$REF" | tar -x
    echo "the large files are in experiments/results/ and docs/management/"
    ;;
save)
    # An index of its own: the index of the work is not touched.
    export GIT_INDEX_FILE="$(git rev-parse --absolute-git-dir)/large-files.index"
    rm -f "$GIT_INDEX_FILE"
    last=$(git rev-parse -q --verify "$REF" || true)
    [ -n "$last" ] && git read-tree "$last"
    # (glob): a * stays inside one folder, so docs/management/build/ is not taken.
    git add -f -- ':(glob)experiments/results/*.json' \
        ':(glob)docs/management/*.zip' ':(glob)docs/management/snapshot/*/*.zip'
    tree=$(git write-tree)
    if [ -z "$last" ] || [ "$tree" != "$(git rev-parse "$last^{tree}")" ]; then
        last=$(git commit-tree "$tree" ${last:+-p "$last"} -m "The large files as of $(date +%F)")
        git update-ref "$REF" "$last"
    fi
    rm -f "$GIT_INDEX_FILE"
    git push origin "$REF"
    echo "$(git ls-tree -r --name-only "$REF" | wc -l) files on $REF"
    ;;
*)
    echo "usage: bash experiments/large_files.sh load|save"
    exit 1
    ;;
esac
