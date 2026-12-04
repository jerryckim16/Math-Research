#!/bin/bash
# Compare a lift3 node list with a ref_lift node list as sets of unit orbits.
# usage: compare_lists.sh p lift3_list ref_list
# Both lists are put in full-orbit canonical form by `ref_lift canon` and sorted.
here=$(cd "$(dirname "$0")" && pwd)
p=$1; a=$2; b=$3
ca=$(mktemp); cb=$(mktemp)
"$here/ref_lift" canon "$p" < "$a" | LC_ALL=C sort -u > "$ca"
"$here/ref_lift" canon "$p" < "$b" | LC_ALL=C sort -u > "$cb"
na=$(wc -l < "$ca"); nb=$(wc -l < "$cb")
oa=$(LC_ALL=C comm -23 "$ca" "$cb" | wc -l); ob=$(LC_ALL=C comm -13 "$ca" "$cb" | wc -l)
rm -f "$ca" "$cb"
echo "$na vs $nb orbits; only first: $oa; only second: $ob"
[ "$oa" = 0 ] && [ "$ob" = 0 ]
