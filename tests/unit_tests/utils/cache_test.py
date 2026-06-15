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

# pylint: disable=import-outside-toplevel, unused-argument

from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

from pytest_mock import MockerFixture


def test_set_and_log_cache_uses_timezone_aware_utc() -> None:
    """Verify set_and_log_cache uses datetime.now(tz=timezone.utc) for dttm."""
    from superset.utils.cache import set_and_log_cache

    fixed_dt = datetime(2024, 6, 1, 12, 0, 0, tzinfo=timezone.utc)

    mock_cache = MagicMock()
    mock_cache.cache = MagicMock()  # not NullCache

    mock_app = MagicMock()
    mock_app.config = {
        "CACHE_DEFAULT_TIMEOUT": 300,
        "STATS_LOGGER": MagicMock(),
        "STORE_CACHE_KEYS_IN_METADATA_DB": False,
    }

    with (
        patch("superset.utils.cache.app", mock_app),
        patch("superset.utils.cache.datetime") as mock_dt,
    ):
        mock_dt.now.return_value = fixed_dt
        mock_dt.side_effect = lambda *a, **kw: datetime(*a, **kw)
        set_and_log_cache(mock_cache, "test_key", {"data": "value"})
        mock_dt.now.assert_called_once_with(tz=timezone.utc)

    cached_value = mock_cache.set.call_args[0][1]
    assert cached_value["dttm"] == "2024-06-01T12:00:00+00:00"


def test_memoized_func(mocker: MockerFixture) -> None:
    """
    Test the ``memoized_func`` decorator.
    """
    from superset.utils.cache import memoized_func

    cache = mocker.MagicMock()

    decorator = memoized_func("db:{self.id}:schema:{schema}:view_list", cache)
    decorated = decorator(lambda self, schema, cache=False: 42)

    self = mocker.MagicMock()
    self.id = 1

    # skip cache
    result = decorated(self, "public", cache=False)
    assert result == 42
    cache.get.assert_not_called()

    # check cache, no cached value
    cache.get.return_value = None
    result = decorated(self, "public", cache=True)
    assert result == 42
    cache.get.assert_called_with("db:1:schema:public:view_list")

    # check cache, cached value
    cache.get.return_value = 43
    result = decorated(self, "public", cache=True)
    assert result == 43
