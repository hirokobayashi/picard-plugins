import importlib
import os
import unittest

from picard.pluginmanager import PluginManager
from picard.webservice import ratecontrol

from test.plugin_test_case import PluginTestCase


class LocalRateLimitTestCase(PluginTestCase):
    def _install_module(self):
        source = os.path.join(
            os.path.dirname(__file__), "..", "plugins", "local_no_ratelimit"
        )
        manager = PluginManager(plugins_directory=self.tmp_directory)
        manager.install_plugin(source)
        self.assertEqual(len(manager.plugins), 1)
        self.set_config_values(setting={"enabled_plugins": ["local_no_ratelimit"]})
        return importlib.import_module("picard.plugins.local_no_ratelimit")

    def test_official_server_delay_is_unchanged(self):
        module = self._install_module()
        self.set_config_values(
            setting={"server_host": "musicbrainz.org", "server_port": 443}
        )
        module.apply_delay()
        self.assertEqual(ratecontrol.current_delay(("musicbrainz.org", 443)), 1000)

    def test_mirror_delay_is_applied_and_tunable(self):
        module = self._install_module()
        self.set_config_values(
            setting={"server_host": "localhost", "server_port": 5000}
        )
        module.apply_delay()
        self.assertEqual(ratecontrol.current_delay(("localhost", 5000)), 100)
        self.set_config_values(setting={"local_ratelimit_delay_ms": 150})
        module.apply_delay()
        self.assertEqual(ratecontrol.current_delay(("localhost", 5000)), 150)
        module.restore_default_delay()
        self.assertEqual(ratecontrol.current_delay(("localhost", 5000)), 1000)


if __name__ == "__main__":
    unittest.main()
