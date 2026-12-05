#!/usr/bin/env bash
# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements. See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership. The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License. You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied. See the License for the
# specific language governing permissions and limitations
# under the License.
set -euo pipefail
cd "$(dirname "$0")"
compose() {
  if docker compose version >/dev/null 2>&1; then
    docker compose -p superset-bulk-filter-demo -f compose.yaml "$@"
  else
    docker-compose -p superset-bulk-filter-demo -f compose.yaml "$@"
  fi
}
case "${1:-help}" in
  build) docker buildx build --load --target custom -f Dockerfile -t superset-custom:6.0.1rc1-bulk-select-v1 ../.. ;;
  up)
    python3 scripts/init_env.py
    compose up -d --no-build --wait --wait-timeout 600
    echo "http://localhost:${DEMO_PORT:-8090}/superset/dashboard/bulk-search-demo/"
    ;;
  credentials) python3 scripts/init_env.py --credentials ;;
  check) python3 scripts/check.py ;;
  down) compose down ;;
  logs) compose logs --tail=100 ;;
  *) echo 'Usage: demo.sh {build|up|credentials|check|down|logs}' ;;
esac
