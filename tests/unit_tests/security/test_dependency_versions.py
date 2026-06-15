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

from pathlib import Path

from packaging.version import Version


def _parse_pinned_version(package: str, requirements_file: str) -> Version:
    """Extract the pinned version of *package* from a pip-compile requirements file."""
    req_path = Path(__file__).resolve().parents[3] / "requirements" / requirements_file
    for line in req_path.read_text().splitlines():
        stripped = line.strip()
        if stripped.lower().startswith(f"{package.lower()}=="):
            return Version(stripped.split("==")[1])
    raise AssertionError(f"{package} not found in {requirements_file}")


def test_paramiko_version_not_vulnerable_to_ghsa_r374(app_context: None) -> None:
    """GHSA-r374-rxx8-8654: paramiko <= 4.0.0 allows SHA-1 in rsakey.py.
    Ensure the pinned version is >= 5.0.0.
    """
    version = _parse_pinned_version("paramiko", "base.txt")
    assert version >= Version("5.0.0"), (
        f"paramiko {version} is vulnerable to GHSA-r374-rxx8-8654; upgrade to >= 5.0.0"
    )


def test_paramiko_importable() -> None:
    """Verify that paramiko can be imported after the upgrade."""
    import paramiko  # noqa: F401

    assert Version(paramiko.__version__) >= Version("5.0.0")
