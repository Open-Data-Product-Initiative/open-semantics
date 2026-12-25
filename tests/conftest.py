"""Fixtures for the standalone extension integration suite."""

import pytest


@pytest.fixture(autouse=True)
def disable_activity_logging_by_default(monkeypatch):
    """Keep unrelated CLI tests from writing workspace activity logs."""
    monkeypatch.setenv("OPEN_DATA_PRODUCTS_ACTIVITY_LOG", "0")
    monkeypatch.setenv("ODPS_DISABLE_INSTALL_METRICS", "1")


@pytest.fixture
def professional_semantics(monkeypatch):
    """Exercise optional commercial integration when its package is available."""
    plugin = pytest.importorskip("professional_semantics")
    plugin.clear_authorization()
    monkeypatch.setattr(plugin.licensing, "require_entitlement", lambda: None)
    yield plugin
    plugin.clear_authorization()


@pytest.fixture(autouse=True)
def semantics_storage_for_cli_tests(request, tmp_path, monkeypatch):
    """Give CLI integration tests explicit, isolated initialized storage."""
    if request.node.module.__name__.split(".")[-1] not in {
        "test_semantics_plugin",
        "test_semantics_batch_workflow",
        "test_semantics_assessment",
        "test_semantics_expansion",
    }:
        return
    from open_data_products_semantics import cli

    original = cli._vocabulary_cache
    initialized = [False]
    fixture_config = tmp_path / "fixture-storage-connections.yaml"

    def cache_for_test(args, mode="normal"):
        if not initialized[0]:
            import os

            if os.name != "posix":
                pytest.skip("Private SQLite storage is not verified on this platform")
            from open_data_products.plugins import open_workspace

            db = tmp_path / "private" / "cache.sqlite3"
            fixture_config.write_text(
                "version: 1\nstorage:\n  path: "
                + str(db)
                + "\n  journal_mode: delete\n"
            )
            open_workspace(
                tmp_path, connections_file=fixture_config
            ).storage.initialize()
            initialized[0] = True
        previous_workspace = getattr(args, "cache_workspace", None)
        previous_config = getattr(args, "config", None)
        args.cache_workspace, args.config = str(tmp_path), str(fixture_config)
        try:
            return original(args, mode)
        finally:
            args.cache_workspace, args.config = previous_workspace, previous_config

    monkeypatch.setattr(cli, "_vocabulary_cache", cache_for_test)
