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
"""Create the isolated 1000-row bulk-filter demonstration dashboard."""

import os
from typing import Any
from urllib.parse import quote

from flask import g

from superset import db, security_manager
from superset.app import create_app
from superset.utils import json

app = create_app()
with app.app_context():
    from superset.connectors.sqla.models import SqlaTable, SqlMetric
    from superset.models.core import Database
    from superset.models.dashboard import Dashboard
    from superset.models.slice import Slice

    admin = security_manager.find_user(
        username=os.environ.get("ADMIN_USERNAME", "admin")
    )
    if admin is None:
        admin = security_manager.add_user(
            username=os.environ["ADMIN_USERNAME"],
            first_name="Demo",
            last_name="Admin",
            email="admin@demo.invalid",
            role=security_manager.find_role("Admin"),
            password=os.environ["ADMIN_PASSWORD"],
        )
    g.user = admin
    database = (
        db.session.query(Database)
        .filter_by(database_name="Bulk filter demo")
        .one_or_none()
    )
    if database is None:
        database = Database(database_name="Bulk filter demo", expose_in_sqllab=False)
        db.session.add(database)
    database.set_sqlalchemy_uri(
        "postgresql+psycopg2://analytics_reader:"
        + quote(os.environ["ANALYTICS_READER_PASSWORD"], safe="")
        + "@postgres:5432/analytics"
    )
    db.session.commit()
    dataset = (
        db.session.query(SqlaTable)
        .filter_by(
            database_id=database.id, schema="pilot", table_name="bulk_search_demo"
        )
        .one_or_none()
    )
    if dataset is None:
        dataset = SqlaTable(
            table_name="bulk_search_demo",
            schema="pilot",
            database=database,
            owners=[admin],
        )
        db.session.add(dataset)
        db.session.flush()
    dataset.fetch_metadata()
    if not any(metric.metric_name == "count" for metric in dataset.metrics):
        dataset.metrics.append(SqlMetric(metric_name="count", expression="COUNT(*)"))
    db.session.commit()
    for column in dataset.columns:
        column.verbose_name = {
            "customer_id": "ID",
            "fio": "ФИО",
            "inn": "ИНН",
            "town": "Город",
        }[column.column_name]
    charts = []
    for title, viz, params in [
        (
            "Пакетный поиск — 1000 клиентов",
            "table",
            {
                "query_mode": "raw",
                "all_columns": ["customer_id", "fio", "inn", "town"],
                "row_limit": 1000,
                "server_pagination": True,
                "server_page_length": 20,
                "include_search": False,
                "show_cell_bars": False,
                "order_by_cols": [json.dumps(["customer_id", True])],
            },
        ),
        (
            "Найдено строк",
            "big_number_total",
            {
                "metric": "count",
                "subheader": "из 1000 тестовых строк",
                "header_font_size": 0.4,
                "subheader_font_size": 0.15,
                "y_axis_format": ",d",
            },
        ),
    ]:
        chart = (
            db.session.query(Slice)
            .filter_by(slice_name=title, datasource_id=dataset.id)
            .one_or_none()
        )
        if chart is None:
            chart = Slice(
                slice_name=title,
                datasource_id=dataset.id,
                datasource_type="table",
                owners=[admin],
            )
            db.session.add(chart)
        chart.viz_type = viz
        chart.params = json.dumps(
            {
                **params,
                "datasource": f"{dataset.id}__table",
                "viz_type": viz,
                "time_range": "No filter",
                "adhoc_filters": [],
            }
        )
        chart.query_context = None
        charts.append(chart)
    db.session.commit()
    layout: dict[str, Any] = {
        "DASHBOARD_VERSION_KEY": "v2",
        "ROOT_ID": {"id": "ROOT_ID", "type": "ROOT", "children": ["GRID_ID"]},
        "GRID_ID": {
            "id": "GRID_ID",
            "type": "GRID",
            "children": [],
            "parents": ["ROOT_ID"],
        },
        "HEADER_ID": {
            "id": "HEADER_ID",
            "type": "HEADER",
            "meta": {"text": "Пакетный поиск: 20 ИНН → 2 строки из 1000"},
        },
        "ROW-CLIENT": {
            "id": "ROW-CLIENT",
            "type": "ROW",
            "children": ["CHART-CLIENT"],
            "parents": ["ROOT_ID", "GRID_ID"],
            "meta": {"background": "BACKGROUND_TRANSPARENT"},
        },
        "CHART-CLIENT": {
            "id": "CHART-CLIENT",
            "type": "CHART",
            "children": [],
            "parents": ["ROOT_ID", "GRID_ID", "ROW-CLIENT"],
            "meta": {
                "chartId": charts[0].id,
                "sliceName": charts[0].slice_name,
                "width": 12,
                "height": 70,
            },
        },
    }
    layout["ROW-COUNT"] = {
        "id": "ROW-COUNT",
        "type": "ROW",
        "children": ["CHART-COUNT"],
        "parents": ["ROOT_ID", "GRID_ID"],
        "meta": {"background": "BACKGROUND_TRANSPARENT"},
    }
    layout["CHART-COUNT"] = {
        "id": "CHART-COUNT",
        "type": "CHART",
        "children": [],
        "parents": ["ROOT_ID", "GRID_ID", "ROW-COUNT"],
        "meta": {
            "chartId": charts[1].id,
            "sliceName": charts[1].slice_name,
            "width": 12,
            "height": 16,
        },
    }
    layout["GRID_ID"]["children"] = ["ROW-COUNT", "ROW-CLIENT"]
    dashboard = (
        db.session.query(Dashboard).filter_by(slug="bulk-search-demo").one_or_none()
    )
    if dashboard is None:
        dashboard = Dashboard(slug="bulk-search-demo", owners=[admin])
        db.session.add(dashboard)
    dashboard.dashboard_title = "Пакетный поиск: 20 ИНН → 2 строки из 1000"
    dashboard.published = True
    dashboard.slices = charts
    dashboard.position_json = json.dumps(layout)
    dashboard.json_metadata = json.dumps(
        {
            "native_filter_configuration": [
                {
                    "id": "NATIVE_FILTER-bulk-demo-inn",
                    "name": "ИНН — вставьте 20 значений",
                    "type": "NATIVE_FILTER",
                    "filterType": "filter_select",
                    "targets": [{"datasetId": dataset.id, "column": {"name": "inn"}}],
                    "scope": {"rootPath": ["ROOT_ID"], "excluded": []},
                    "cascadeParentIds": [],
                    "defaultDataMask": {
                        "extraFormData": {},
                        "filterState": {},
                        "ownState": {},
                    },
                    "controlValues": {
                        "enableEmptyFilter": False,
                        "multiSelect": True,
                        "searchAllOptions": True,
                        "inverseSelection": False,
                    },
                }
            ],
            "refresh_frequency": 0,
        }
    )
    db.session.commit()
    access = security_manager.find_permission_view_menu(
        "datasource_access", dataset.perm
    )
    if access is None:
        raise RuntimeError("Demo dataset permission was not created")
    viewer_role = security_manager.add_role("BulkFilterDemo")
    if access not in viewer_role.permissions:
        viewer_role.permissions.append(access)
    db.session.commit()
    viewer = security_manager.find_user(username=os.environ["VIEWER_USERNAME"])
    if viewer is None:
        security_manager.add_user(
            username=os.environ["VIEWER_USERNAME"],
            first_name="Demo",
            last_name="Viewer",
            email="viewer@demo.invalid",
            role=[security_manager.find_role("Gamma"), viewer_role],
            password=os.environ["VIEWER_PASSWORD"],
        )
    print(
        f"Demo ready: dataset={dataset.id}, "
        "dashboard=/superset/dashboard/bulk-search-demo/"
    )
