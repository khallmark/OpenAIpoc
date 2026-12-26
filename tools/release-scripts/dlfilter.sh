# GitHub's signing route cannot add executable files, so call the scripts through bash and set the bit in the download.
f=.github/workflows/downloads.yml; [ -f $f ] && sed -i -E 's#^( +)tools/downloads/(kit|package)\.sh#\1bash tools/downloads/\2.sh#' $f
p=tools/downloads/package.sh; [ -f $p ] && sed -i -E 's#^(\t)cp "\$root"/tools/downloads/macos/\*\.command "\$out/"$#&\n\1chmod +x "$out"/*.command#' $p
[ -d tools/downloads ] && find tools/downloads -type f -exec chmod 644 {} +
true
