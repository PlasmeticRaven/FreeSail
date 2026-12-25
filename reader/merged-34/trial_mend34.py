# ruff: noqa
"""The line says that the rules' captain commands her only where he does: python trial_mend34.py <copy>"""
import sys
p=f"{sys.argv[1]}/freesail/agents/harness.py"; s=open(p).read()
o='''                f"({self.agent.released_reason}); the rules-based captain commands her.",
'''
n='''                f"({self.agent.released_reason}); "
                + (
                    "the rules-based captain commands her."
                    if cap.active
                    else "the station may be taken again."
                ),
'''
assert s.count(o)==1; open(p,"w").write(s.replace(o,n))
