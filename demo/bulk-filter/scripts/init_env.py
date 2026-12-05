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
"""Create local demo secrets without replacing an existing environment."""

import os
import secrets
import sys
from pathlib import Path

path = Path(__file__).resolve().parents[1] / ".env"
if not path.exists():
    values = {
        key: secrets.token_hex(24)
        for key in (
            "POSTGRES_PASSWORD",
            "SUPERSET_DB_PASSWORD",
            "ANALYTICS_OWNER_PASSWORD",
            "ANALYTICS_READER_PASSWORD",
            "SUPERSET_SECRET_KEY",
            "ADMIN_PASSWORD",
            "VIEWER_PASSWORD",
        )
    }
    values.update(ADMIN_USERNAME="admin", VIEWER_USERNAME="demo_viewer")
    with os.fdopen(
        os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w"
    ) as stream:
        stream.writelines(f"{key}={value}\n" for key, value in values.items())
if "--credentials" in sys.argv:
    values = dict(
        line.split("=", 1) for line in path.read_text().splitlines() if "=" in line
    )
    print(
        "URL: http://localhost:"
        + os.environ.get("DEMO_PORT", "8090")
        + "/superset/dashboard/bulk-search-demo/"
    )
    print("Login:", values["VIEWER_USERNAME"])
    print("Password:", values["VIEWER_PASSWORD"])
else:
    print("Local .env ready; credentials preserved.")
