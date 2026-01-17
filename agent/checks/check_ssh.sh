#!/bin/bash
# Check SSH Compliance
# Returns 0 if Compliant, 1 if Drifted

if grep -E "^PermitRootLogin (no|prohibit-password)" /etc/ssh/sshd_config > /dev/null; then
    exit 0
else
    # It might be commented out (default is prohibit-password on some, yes on others).
    # To be strict, we require explicit setting.
    exit 1
fi
