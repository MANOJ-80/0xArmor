#!/bin/bash
# Check UFW Compliance

if command -v ufw > /dev/null; then
    if ufw status | grep -q "Status: active"; then
        exit 0
    fi
fi
exit 1
