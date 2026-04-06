#!/bin/bash

set -e

echo "Cloning dependency repos"
git submodule update --init --recursive

touch "ros2_ws/src/uav_trajectories/COLCON_IGNORE"

echo "Starting Docker build"
docker-compose up -d --build
