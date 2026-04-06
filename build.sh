#!/bin/bash

set -e

TARGET_DIR="ros2_ws/src"

REPO_1="https://github.com/IMRCLab/crazyswarm2.git"
REPO_2="https://github.com/IMRCLab/motion_capture_tracking.git"
REPO_3="https://github.com/whoenig/uav_trajectories.git"

cd "$TARGET_DIR"

echo "Cloning dependency repos"

git clone --recursive --depth 1 "$REPO_1"
git clone --recursive --depth 1 "$REPO_2"
git clone --recursive --depth 1 "$REPO_3"

touch "uav_trajectories/COLCON_IGNORE"

cd ../..

echo "Starting Docker build"

docker compose up -d --build
