#!/bin/bash
cd "$(dirname "$(readlink -f "$0")")"
./kur.sh && ./IT-TEAM-AI-x86_64.AppImage
