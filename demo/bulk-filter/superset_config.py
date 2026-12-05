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
import os
from urllib.parse import quote

SECRET_KEY = os.environ["SUPERSET_SECRET_KEY"]
SQLALCHEMY_DATABASE_URI = (
    "postgresql+psycopg2://superset_meta:"
    + quote(os.environ["SUPERSET_DB_PASSWORD"], safe="")
    + "@postgres:5432/superset"
)
SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
WTF_CSRF_ENABLED = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
# The pilot is served over HTTP on the loopback interface only.
SESSION_COOKIE_SECURE = False
TALISMAN_ENABLED = False
ENABLE_PROXY_FIX = False
RATELIMIT_STORAGE_URI = "memory://"
ROW_LIMIT = 10000
SQL_MAX_ROW = 100000
SAMPLES_ROW_LIMIT = 1000
SUPERSET_WEBSERVER_TIMEOUT = 60
FEATURE_FLAGS = {
    "GLOBAL_ASYNC_QUERIES": False,
    "ALLOW_FULL_CSV_EXPORT": False,
    "ENABLE_TEMPLATE_PROCESSING": False,
}
# No shared cache/broker: this is a small synchronous functional pilot.
DATA_CACHE_CONFIG = {"CACHE_TYPE": "NullCache"}
CACHE_CONFIG = {"CACHE_TYPE": "NullCache"}
FILTER_STATE_CACHE_CONFIG = {
    "CACHE_TYPE": "SupersetMetastoreCache",
    "CACHE_DEFAULT_TIMEOUT": 86400,
    "CACHE_KEY_PREFIX": "pilot_filter_",
}
EXPLORE_FORM_DATA_CACHE_CONFIG = {
    "CACHE_TYPE": "SupersetMetastoreCache",
    "CACHE_DEFAULT_TIMEOUT": 86400,
    "CACHE_KEY_PREFIX": "pilot_explore_",
}
LANGUAGES = {
    "en": {"flag": "us", "name": "English"},
    "ru": {"flag": "ru", "name": "Russian"},
}
BABEL_DEFAULT_LOCALE = "en"
