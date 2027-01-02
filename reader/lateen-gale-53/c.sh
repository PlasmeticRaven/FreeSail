cd $(dirname $0)/..; P=v311b/bin/python
(echo "$P lg53/sv53.py b1 > lg53/sv-b1.txt"; echo "$P lg53/fore53.py b0 > lg53/fore-b0.txt"; echo "$P lg53/fore53.py b1 > lg53/fore-b1.txt"; echo "$P lg53/sv53.py b0 PLAY > lg53/svx-play.txt; $P lg53/sv53.py b1 READ > lg53/svx-read.txt") | xargs -P2 -I{} sh -c 'timeout 3400 sh -c "{} 2>&1"'
touch lg53/c.done
