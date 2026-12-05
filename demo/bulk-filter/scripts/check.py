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
"""Verify the standalone demo using the read-only viewer's API session."""

import http.cookiejar
import json  # noqa: TID251
import os
import urllib.request
from pathlib import Path
from typing import Any, Optional

root = Path(__file__).resolve().parents[1]
env = dict(
    line.split("=", 1)
    for line in (root / ".env").read_text().splitlines()
    if "=" in line
)
base = "http://localhost:" + os.environ.get("DEMO_PORT", "8090")
opener = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
)
headers = {"Content-Type": "application/json"}


def request(path: str, body: Optional[dict[str, Any]] = None) -> Any:
    req = urllib.request.Request(  # noqa: S310
        base + path,
        headers=headers,
        data=json.dumps(body).encode() if body is not None else None,
    )
    with opener.open(req, timeout=60) as response:
        return json.load(response)


login = request(
    "/api/v1/security/login",
    {
        "username": env["VIEWER_USERNAME"],
        "password": env["VIEWER_PASSWORD"],
        "provider": "db",
    },
)
headers["Authorization"] = "Bearer " + login["access_token"]
headers["X-CSRFToken"] = request("/api/v1/security/csrf_token/")["result"]
headers["Referer"] = base + "/"
dashboard = request("/api/v1/dashboard/bulk-search-demo")["result"]
metadata = json.loads(dashboard["json_metadata"])
dataset_id = metadata["native_filter_configuration"][0]["targets"][0]["datasetId"]
values = (root / "inn-20.txt").read_text().splitlines()
assert len(values) == len(set(values)) == 20


def data(query: dict[str, Any]) -> Any:
    result = request(
        "/api/v1/chart/data",
        {
            "datasource": {"id": dataset_id, "type": "table"},
            "queries": [query],
            "result_format": "json",
            "result_type": "full",
            "force": True,
        },
    )
    return result["result"][0]["data"]


query = {"columns": [], "metrics": ["count"], "row_limit": 1, "time_range": "No filter"}
assert data(query)[0]["count"] == 1000
filters = [{"col": "inn", "op": "IN", "val": values}]
assert data({**query, "filters": filters})[0]["count"] == 2
rows = data(
    {
        "columns": ["customer_id", "fio", "inn"],
        "metrics": [],
        "row_limit": 1000,
        "time_range": "No filter",
        "filters": filters,
    }
)
assert sorted(row["customer_id"] for row in rows) == [17, 842]
print("PASS: viewer access; 1000 rows; 20 unique inputs; exactly 2 matching rows.")
