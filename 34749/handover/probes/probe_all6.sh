#!/bin/bash
# apply|revert every #34749 probe in one go, in the dir $2 (sliver, split/glue, wide seams, VGAP, GAPCLOSE)
set -e; m=$1; W=$2; H=handover; O=ws
cd $W
python -I $H/probe_sliver.py $m
python -I $H/probe_split_glue.py $m
python -I $O/probe_ws6.py $m $W
python -I $O/probe_more.py $m $W
echo "probe_all $m ok"
