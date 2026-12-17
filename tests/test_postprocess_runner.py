import subprocess
import sys
import tempfile
import unittest

from smartstitch.core.services import PostProcessRunner


def _command(code: str) -> str:
    return '"{}" -c "{}"'.format(sys.executable, code)


class PostProcessRunnerTest(unittest.TestCase):
    def test_success_message_after_zero_exit(self):
        messages = []
        with tempfile.TemporaryDirectory() as tmp:
            PostProcessRunner().call_external_func(
                tmp, _command("print('done')"), messages.append
            )
        self.assertIn("Post process started!\n", messages)
        self.assertTrue(any("finished successfully" in m for m in messages))

    def test_failed_command_raises_and_does_not_claim_success(self):
        messages = []
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(subprocess.CalledProcessError):
                PostProcessRunner().call_external_func(
                    tmp, _command("import sys; sys.exit(3)"), messages.append
                )
        self.assertFalse(any("finished successfully" in m for m in messages))


if __name__ == "__main__":
    unittest.main()
