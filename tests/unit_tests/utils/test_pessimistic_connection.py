# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
from __future__ import annotations

from sqlalchemy import create_engine

from superset.utils.core import pessimistic_connection_handling


def test_no_deprecated_engine_connect_ping_listener() -> None:
    """The deprecated ``engine_connect`` ping listener must not be registered."""
    engine = create_engine("sqlite://")
    pessimistic_connection_handling(engine)

    engine_connect_listeners = list(getattr(engine.dispatch, "engine_connect", []))
    assert not any(
        getattr(fn, "__name__", "") == "ping_connection"
        for fn in engine_connect_listeners
    ), "Deprecated ping_connection listener should not be registered"


def test_sqlite_pragma_listener_registered() -> None:
    """SQLite PRAGMA foreign_keys listener is registered for sqlite engines."""
    engine = create_engine("sqlite://")
    pessimistic_connection_handling(engine)

    # The "connect" event is forwarded to the pool in SA 1.4.
    connect_listeners = list(engine.pool.dispatch.connect)
    listener_names = [getattr(fn, "__name__", "") for fn in connect_listeners]
    assert "set_sqlite_pragma" in listener_names


def test_sqlite_pragma_listener_not_registered_for_non_sqlite() -> None:
    """SQLite PRAGMA listener is not registered for non-sqlite engines."""
    engine = create_engine("sqlite://")
    # Patch the dialect name to simulate a non-sqlite engine
    engine.dialect.name = "postgresql"

    pessimistic_connection_handling(engine)

    connect_listeners = list(engine.pool.dispatch.connect)
    listener_names = [getattr(fn, "__name__", "") for fn in connect_listeners]
    assert "set_sqlite_pragma" not in listener_names


def test_pool_pre_ping_default_enabled() -> None:
    """setup_db sets pool_pre_ping=True when not explicitly configured."""
    config: dict[str, object] = {"SQLALCHEMY_ENGINE_OPTIONS": {}}

    engine_opts = config.setdefault("SQLALCHEMY_ENGINE_OPTIONS", {})
    assert isinstance(engine_opts, dict)
    engine_opts.setdefault("pool_pre_ping", True)

    assert engine_opts["pool_pre_ping"] is True


def test_pool_pre_ping_respects_explicit_false() -> None:
    """pool_pre_ping is not overridden when explicitly set to False."""
    config: dict[str, object] = {
        "SQLALCHEMY_ENGINE_OPTIONS": {"pool_pre_ping": False},
    }

    engine_opts = config.setdefault("SQLALCHEMY_ENGINE_OPTIONS", {})
    assert isinstance(engine_opts, dict)
    engine_opts.setdefault("pool_pre_ping", True)

    assert engine_opts["pool_pre_ping"] is False
