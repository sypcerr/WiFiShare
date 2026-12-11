import sys,unittest,tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import backend
class BackendTest(unittest.TestCase):
    def test_adapter_detection(self):
        def nm(*args,**kw):
            if args[0]=='-t':return 'enp3s0:ethernet:connected\nwlp2s0:wifi:disconnected\nwlan9:wifi:disconnected'
            if args[1]=='WIFI-PROPERTIES.AP':return 'yes' if args[-1]=='wlp2s0' else 'no'
            return 'yes'
        with patch.object(backend,'nm',side_effect=nm):
            self.assertEqual(backend.adapters(),[('wlp2s0',['bg','a'],'disconnected')])
    def test_invalid_ssid(self):
        with self.assertRaises(ValueError):backend.set_ssid('x'*33)
    def test_invalid_password(self):
        with self.assertRaises(ValueError):backend.wifi_set_password('short')
    def test_config(self):
        with tempfile.TemporaryDirectory() as td,patch.object(backend,'BASE',Path(td)),patch.object(backend,'PROFILE',Path(td)/'profile.json'):
            backend.save_config(band='a')
            backend.save_config(ssid='Example')
            self.assertEqual(backend.config(),{'band':'a','ssid':'Example'})
    def test_refuse_connected_uplink(self):
        with patch.object(backend,'wifi_state',return_value=False),patch.object(backend,'selected_adapter',return_value=('wlp2s0',['bg'],'connected')):
            with self.assertRaises(RuntimeError):backend.toggle_hotspot(True)
