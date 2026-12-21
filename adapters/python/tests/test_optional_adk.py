"""``google-adk`` is optional: the client imports without it, the plugin asks for the extra."""

from __future__ import annotations

import subprocess
import sys
import textwrap

import pytest


def test_client_imports_without_google_adk():
    # A fresh interpreter with google.adk blocked, the way a client-only install looks.
    script = textwrap.dedent(
        """
        import sys

        class Blocker:
            def find_spec(self, name, path=None, target=None):
                if name == "google.adk" or name.startswith("google.adk."):
                    raise ImportError("No module named 'google.adk'")
                return None

        sys.meta_path.insert(0, Blocker())
        for mod in [m for m in sys.modules if m == "google.adk" or m.startswith("google.adk.")]:
            del sys.modules[mod]

        from regulus_adk import Decision, RegulusClient, RegulusUnavailableError, state

        assert RegulusClient("http://127.0.0.1:8787").base_url == "http://127.0.0.1:8787"
        assert state.PURPOSE_CODE

        import regulus_adk

        assert "RegulusPlugin" in dir(regulus_adk)
        try:
            regulus_adk.RegulusPlugin
        except ImportError as exc:
            assert "regulus-adk[adk]" in str(exc), exc
        else:
            raise AssertionError("RegulusPlugin should need the adk extra")
        print("client-only ok")
        """
    )
    result = subprocess.run(
        [sys.executable, "-c", script], capture_output=True, text=True, timeout=60
    )
    assert result.returncode == 0, result.stderr
    assert "client-only ok" in result.stdout


def test_plugin_imports_with_google_adk():
    pytest.importorskip("google.adk")
    from regulus_adk import RegulusPlugin

    assert RegulusPlugin.__name__ == "RegulusPlugin"
