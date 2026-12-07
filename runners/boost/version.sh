#!/usr/bin/env bash
# Print the installed Boost version (e.g. 1.91.0) from boost/version.hpp.
v=$(echo '#include <boost/version.hpp>
BOOST_VERSION' | ${CXX:-g++} ${BOOST_INCLUDE:+-I"$BOOST_INCLUDE"} -E -P -x c++ - | tail -n1 | tr -d ' ')
echo "$((v / 100000)).$((v / 100 % 1000)).$((v % 100))"
