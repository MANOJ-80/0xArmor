#!/bin/bash
# Check Password Policy Compliance

if grep -q "minlen = 12" /etc/security/pwquality.conf 2>/dev/null; then
    exit 0
else
    exit 1
fi
