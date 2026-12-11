#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
mkdir -p build
python3 tools/cli/efpga.py pack --lut 0x6996 --output build/parity.demo
python3 tools/cli/efpga.py inspect build/parity.demo
