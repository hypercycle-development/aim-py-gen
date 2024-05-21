#!/bin/bash

# Usage: ./build_all.sh <parent_directory> <version> <docker_registry> [suffix] [--nopush]

PARENT_DIR=$1
VERSION=$2
DOCKER_REGISTRY=$3
SUFFIX=$4
NOPUSH=$5

if [ -z "$PARENT_DIR" ] || [ -z "$VERSION" ] || [ -z "$DOCKER_REGISTRY" ]; then
    echo "Usage: ./build_all.sh <parent_directory> <version> <docker_registry> [suffix] [--nopush]"
    exit 1
fi

for folder in "$PARENT_DIR"/*/; do
    folder=${folder%*/}
    PROJECT_NAME=$(basename "$folder")
    if [ -n "$SUFFIX" ]; then
        TARGET_VERSION="${VERSION}-${SUFFIX}"
    else
        TARGET_VERSION="$VERSION"
    fi
    ./build.sh "$folder" "$TARGET_VERSION" "$DOCKER_REGISTRY" "$NOPUSH"
done
