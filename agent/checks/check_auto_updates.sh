#!/bin/bash
# Check Auto-Updates Compliance

if [ -f /etc/apt/apt.conf.d/20auto-upgrades ]; then
    exit 0
else
    exit 1
fi
