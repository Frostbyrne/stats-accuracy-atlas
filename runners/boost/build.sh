#!/usr/bin/env bash
# Build the Boost.Math runner (header-only; needs libboost-dev / boost headers).
# Optional: BOOST_INCLUDE=/path/to/boost_1_xx_0 to use an unpacked release tarball instead of system headers.
set -euo pipefail
cd "$(dirname "$0")"
${CXX:-g++} -O2 -std=c++17 ${BOOST_INCLUDE:+-I"$BOOST_INCLUDE"} -o boost_runner main.cpp
