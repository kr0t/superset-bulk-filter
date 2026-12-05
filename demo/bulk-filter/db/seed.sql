-- Licensed to the Apache Software Foundation (ASF) under one
-- or more contributor license agreements. See the NOTICE file
-- distributed with this work for additional information
-- regarding copyright ownership. The ASF licenses this file
-- to you under the Apache License, Version 2.0 (the
-- "License"); you may not use this file except in compliance
-- with the License. You may obtain a copy of the License at
--
--   http://www.apache.org/licenses/LICENSE-2.0
--
-- Unless required by applicable law or agreed to in writing,
-- software distributed under the License is distributed on an
-- "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
-- KIND, either express or implied. See the License for the
-- specific language governing permissions and limitations
-- under the License.
\set ON_ERROR_STOP on
BEGIN;
CREATE SCHEMA IF NOT EXISTS pilot AUTHORIZATION analytics_owner;
GRANT USAGE ON SCHEMA pilot TO analytics_reader;
CREATE TABLE IF NOT EXISTS pilot.bulk_search_demo (
    customer_id integer PRIMARY KEY,
    fio text NOT NULL,
    inn varchar(12) NOT NULL UNIQUE,
    town text NOT NULL
);
INSERT INTO pilot.bulk_search_demo (customer_id, fio, inn, town)
SELECT i,
       CASE i WHEN 17 THEN 'Иванов Иван Иванович'
              WHEN 842 THEN 'Петрова Анна Сергеевна'
              ELSE 'Тестовый клиент ' || lpad(i::text, 4, '0') END,
       (770000000000::bigint + i)::text,
       (ARRAY['Москва', 'Казань', 'Самара', 'Тула'])[1 + (i % 4)]
FROM generate_series(1, 1000) AS s(i)
ON CONFLICT (customer_id) DO UPDATE
SET fio=EXCLUDED.fio, inn=EXCLUDED.inn, town=EXCLUDED.town;
GRANT SELECT ON pilot.bulk_search_demo TO analytics_reader;
COMMIT;
ANALYZE pilot.bulk_search_demo;
