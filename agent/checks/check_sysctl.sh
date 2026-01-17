#!/bin/bash
# Check Sysctl Compliance

# Check active kernel state, NOT file.
VAL=$(sysctl -n net.ipv4.ip_forward 2>/dev/null)
if [ "$VAL" == "0" ]; then
    exit 0
else
    exit 1
fi
