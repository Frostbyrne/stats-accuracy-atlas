#!/usr/bin/env bash
# Download the latest released Apache Commons jars from Maven Central.
set -euo pipefail
cd "$(dirname "$0")/runners/java" && rm -rf lib && mkdir lib && cd lib
latest() { curl -sf "https://repo1.maven.org/maven2/org/apache/commons/$1/maven-metadata.xml" | grep -oP '(?<=<release>)[^<]+'; }
for a in commons-statistics-distribution commons-numbers-gamma commons-numbers-core commons-numbers-fraction \
         commons-numbers-rootfinder commons-rng-client-api commons-rng-sampling commons-math3; do
  v=$(latest "$a"); curl -sfO "https://repo1.maven.org/maven2/org/apache/commons/$a/$v/$a-$v.jar"; echo "$a $v"
done
