$ErrorActionPreference = "Stop"

Write-Host "Cloning dependency repos"
git submodule update --init --recursive

# Create the file (equivalent to `touch`)
$path = "ros2_ws/src/uav_trajectories/COLCON_IGNORE"
if (!(Test-Path $path)) {
    New-Item -ItemType File -Path $path | Out-Null
}

Write-Host "Starting Docker build"
docker-compose up -d --build
