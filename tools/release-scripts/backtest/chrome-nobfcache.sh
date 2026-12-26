#!/bin/bash
# Chrome without the page cache behind the Back button.
exec /usr/bin/google-chrome --disable-features=BackForwardCache "$@"
