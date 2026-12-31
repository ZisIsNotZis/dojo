set -eu
cd "$(dirname "$0")"
python3 -B -m unittest tests.test_explicit_fact
for name in score limits; do
    python3 -B "$name.py" | diff -u "$name.txt" -
done
cat score.txt limits.txt
