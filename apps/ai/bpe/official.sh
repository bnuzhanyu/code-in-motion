#!/bin/bash
# Run from repository root. Pinned upstream Git blob IDs, including the pickle.
set -eu
export PYTHONPATH="$PWD/apps/ai/bpe"
work=output/bpe/build/official
mkdir -p "$work/tests/"{fixtures,_snapshots}
(
cd "$work/tests"
touch __init__.py
while read -r sha item; do
  if [[ ! -s $item || $(git hash-object "$item") != "$sha" ]]; then
    for attempt in {1..10}; do
      curl -C - -fsSL --retry 3 --max-time 600 -H 'Accept: application/vnd.github.raw+json' \
      "https://api.github.com/repos/stanford-cs336/assignment1-basics/git/blobs/$sha" -o "$item.download" && break
    done
    test "$(git hash-object "$item.download")" = "$sha"
    mv "$item.download" "$item"
  fi
done <<'BLOBS'
4b32c3aa1c16ce9313e4b8b1c0a9e9972d289ad1 common.py
2cf0edb0ec6e657bc9230ad5bc099958b2408067 test_train_bpe.py
3350175a25733de3513ff87df4b2ec6c02625d5f conftest.src
2c1f08d50088d5610e216d2ffcaa7497339cffe0 fixtures/corpus.en
b25985273d3505a03ba528433153216125ecea9c fixtures/train-bpe-reference-merges.txt
3c164bf2121aca255c590d4262437a42f26192ac fixtures/train-bpe-reference-vocab.json
47bb966e25ddeea7daa89b50847388f57a60b152 _snapshots/test_train_bpe_special_tokens.pkl
4632b496ae5ecea74d92c19ee3b9a92c57547aa1 fixtures/tinystories_sample_5M.txt
BLOBS
# Keep the official Snapshot fixture, omit unrelated Torch fixtures and type bound.
{ sed -n '1,4p;6p;11,14p;95,166p' conftest.src | sed 's/Snapshot\[A: (np.ndarray, Tensor)\]/Snapshot[A]/'; } > conftest.py
echo 'from trainer import run_train_bpe' > adapters.py
)
uv run --no-project --python 3.12 --with regex==2026.12.19 --with pytest --with numpy python -c \
'import os,pytest,sys; os.chdir(sys.argv[1]); raise SystemExit(pytest.main(["-q","tests/test_train_bpe.py","--durations=3"]))' "$work"
