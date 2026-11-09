#!/usr/bin/env bash
# Download Pakistan OSM extract and build the OSRM graph (MLD). Run once, then `docker compose --profile routing up -d osrm`.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p data && cd data
[ -f pakistan-latest.osm.pbf ] || curl -L -o pakistan-latest.osm.pbf https://download.geofabrik.de/asia/pakistan-latest.osm.pbf
IMG=ghcr.io/project-osrm/osrm-backend:v5.27.1
docker run --rm -t -v "$PWD:/data" $IMG osrm-extract -p /opt/car.lua /data/pakistan-latest.osm.pbf
docker run --rm -t -v "$PWD:/data" $IMG osrm-partition /data/pakistan-latest.osrm
docker run --rm -t -v "$PWD:/data" $IMG osrm-customize /data/pakistan-latest.osrm
echo "OSRM ready. Set OSRM_URL=http://localhost:5000 in .env"
