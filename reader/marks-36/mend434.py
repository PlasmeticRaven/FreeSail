# ruff: noqa
"""434's should: her log is held to the save's too, where the save has it. python mend434.py <copy>"""
import sys
p=f"{sys.argv[1]}/freesail/core/replay.py"; s=open(p).read()
def sub(o,n):
    global s; assert s.count(o)==1,(o,s.count(o)); s=s.replace(o,n)
sub('''        "digest": game.log.digest(),
    }


def _rig_word_now''','''        "digest": game.log.digest(),
        "of_a_ship": hers[1],  # her log's, for the load to hold to the save's of her
    }


def _rig_word_now''')
sub('''        if logs and header.get("digest") not in logs:
            return False
''','''        if logs and not {header.get("digest"), header.get("of_a_ship", header.get("digest"))} <= logs:
            return False
''')
open(p,"w").write(s)
