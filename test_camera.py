import sys
import unittest
from unittest.mock import MagicMock, patch
import vr_camera_test


class CaptureTests(unittest.TestCase):
    def test_unavailable(self):
        cv, mp = MagicMock(), MagicMock()
        cap = cv.VideoCapture.return_value
        cap.isOpened.return_value = False
        with patch.dict(sys.modules, {"cv2":cv, "mediapipe":mp}):
            with self.assertRaises(RuntimeError):
                vr_camera_test.main(5)
        cv.VideoCapture.assert_called_once_with(5)
        cap.release.assert_called_once()
        mp.solutions.hands.Hands.return_value.close.assert_called_once()
