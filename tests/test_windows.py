import sys
import unittest
from gamenet.network import IcmpProbe

@unittest.skipUnless(sys.platform=="win32", "Windows native API")
class WindowsTest(unittest.TestCase):
    def test_icmp_loopback(self):
        with IcmpProbe() as probe:
            result=probe.ping("127.0.0.1")
        self.assertEqual(result.status,"ok",result.detail)
        self.assertGreaterEqual(result.ms,0)

    def test_audio_imports(self):
        from pycaw.pycaw import AudioUtilities
        from pycaw.api.endpointvolume import IAudioMeterInformation
        self.assertTrue(callable(AudioUtilities.GetAllSessions))
        self.assertIsNotNone(IAudioMeterInformation)
