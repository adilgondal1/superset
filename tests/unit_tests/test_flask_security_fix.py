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
"""Tests for GHSA-68rp-wp8r-4726 Flask security fix.

Verifies that the installed Flask version is >= 3.1.3, which resolves the
missing ``Vary: Cookie`` header vulnerability.
"""
from packaging.version import Version

import flask


def test_flask_version_resolves_ghsa_68rp_wp8r_4726() -> None:
    """Flask must be >= 3.1.3 to include the fix for GHSA-68rp-wp8r-4726."""
    assert Version(flask.__version__) >= Version("3.1.3")


def test_flask_session_sets_vary_cookie_on_in_operator() -> None:
    """The ``in`` operator on session must trigger the Vary: Cookie header."""
    app = flask.Flask(__name__)
    app.secret_key = "test-secret"

    @app.route("/check")
    def _check() -> str:
        # Accessing session via ``in`` was the code path that missed the header
        _ = "key" in flask.session
        return "ok"

    with app.test_client() as client:
        resp = client.get("/check")
        assert resp.status_code == 200
        vary = resp.headers.get("Vary", "")
        assert "Cookie" in vary
