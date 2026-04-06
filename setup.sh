#!/bin/bash

set -e

echo "Cloning dependency repos"

git submodule update --init --recursive

cd ../..

echo "Starting Docker build"

docker compose up -d --build
