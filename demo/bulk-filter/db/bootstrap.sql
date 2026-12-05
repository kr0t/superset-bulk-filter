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
CREATE ROLE superset_meta LOGIN PASSWORD :'meta_password';
CREATE ROLE analytics_owner LOGIN PASSWORD :'owner_password';
CREATE ROLE analytics_reader LOGIN PASSWORD :'reader_password';
CREATE DATABASE superset OWNER superset_meta;
CREATE DATABASE analytics OWNER analytics_owner;
REVOKE ALL ON DATABASE superset FROM PUBLIC;
REVOKE ALL ON DATABASE analytics FROM PUBLIC;
GRANT CONNECT ON DATABASE analytics TO analytics_reader;
ALTER ROLE analytics_reader SET default_transaction_read_only = on;
ALTER ROLE analytics_reader SET statement_timeout = '45s';
ALTER ROLE analytics_reader CONNECTION LIMIT 20;
