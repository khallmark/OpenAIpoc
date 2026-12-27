#!/bin/bash
# job2.sh: once /tmp/job.done is there, run /tmp/job2.txt; writes /tmp/job2.done.
cd /home/user/workspace/repo; export PATH="$HOME/.local/bin:$PATH"; [ -f /tmp/job2.done ] && sleep infinity
while [ ! -f /tmp/job.done ]; do sleep 1; done
bash /tmp/job2.txt > /tmp/job2.log 2>&1; echo done > /tmp/job2.done; sleep infinity
