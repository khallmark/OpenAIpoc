#!/bin/bash
# job.sh: run /tmp/job.txt once as a service; writes /tmp/job.done.
cd /home/user/workspace/repo; export PATH="$HOME/.local/bin:$PATH"; [ -f /tmp/job.done ] && sleep infinity
bash /tmp/job.txt > /tmp/job.log 2>&1; echo done > /tmp/job.done; sleep infinity
