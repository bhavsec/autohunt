"""Screen selection must preserve UTF-8 mouse input on macOS and over SSH."""

import io
import os
import sys
import unittest
from subprocess import CompletedProcess
from unittest.mock import Mock, patch

from autohunt import launcher


class ScreenLauncherTests(unittest.TestCase):
    def setUp(self):
        environment = patch.dict(os.environ, {}, clear=True)
        environment.start()
        self.addCleanup(environment.stop)

    def test_ssh_path_with_legacy_screen_uses_modern_homebrew_screen(self):
        def version(command, **kwargs):
            if command[0] == "/usr/bin/screen":
                return CompletedProcess(command, 1, "Screen version 4.00.03 (FAU)")
            if command[0] == "/usr/local/opt/screen/bin/screen":
                return CompletedProcess(command, 0, "Screen version 5.0.4 (GNU)")
            raise FileNotFoundError(command[0])

        with (
            patch.object(launcher.shutil, "which", return_value="/usr/bin/screen"),
            patch.object(launcher.subprocess, "run", side_effect=version),
        ):
            self.assertEqual(
                launcher.screen_executable(), "/usr/local/opt/screen/bin/screen"
            )

    def test_unsupported_screen_does_not_start_a_tui_that_will_crash(self):
        with (
            patch.object(launcher.shutil, "which", return_value="/usr/bin/screen"),
            patch.object(
                launcher.subprocess, "run",
                return_value=CompletedProcess([], 1, "Screen version 4.00.03 (FAU)"),
            ),
            patch.object(launcher.subprocess, "call") as start,
        ):
            with self.assertRaisesRegex(SystemExit, "brew install screen"):
                launcher.run([])
        start.assert_not_called()

    def test_interactive_launch_keeps_screen_session_prefix_and_resume(self):
        with (
            patch.object(launcher, "screen_executable", return_value="/modern/screen"),
            patch.object(launcher, "_terminal_without_flow_control") as flow,
            patch.object(launcher, "_reset_mouse_tracking") as reset,
            patch.object(launcher.subprocess, "call", return_value=0) as start,
        ):
            with self.assertRaises(SystemExit) as exit_context:
                launcher.run(["--resume", "session-fixture"])
        self.assertEqual(exit_context.exception.code, 0)
        command = start.call_args.args[0]
        self.assertEqual(command[0], "/modern/screen")
        self.assertIn("screen-256color", command)
        self.assertIn("-fn", command)
        self.assertEqual(command[command.index("-S") + 1], "autohunt")
        self.assertEqual(command[command.index("-e") + 1], "^Gg")
        self.assertEqual(command[-2:], ["--resume", "session-fixture"])
        reset.assert_called_once()
        flow.assert_called_once_with()

    @unittest.skipIf(sys.platform == "win32", "POSIX terminal settings")
    def test_terminal_flow_control_is_restored_after_detach(self):
        import pty
        import termios

        master, slave = pty.openpty()
        self.addCleanup(os.close, master)
        self.addCleanup(os.close, slave)
        with os.fdopen(os.dup(slave)) as stream, patch.object(launcher.sys, "stdin", stream):
            original = termios.tcgetattr(slave)
            original[0] |= termios.IXON | termios.IXOFF
            termios.tcsetattr(slave, termios.TCSANOW, original)
            with launcher._terminal_without_flow_control():
                self.assertFalse(termios.tcgetattr(slave)[0] & (termios.IXON | termios.IXOFF))
            self.assertEqual(termios.tcgetattr(slave), original)

    @unittest.skipIf(sys.platform == "win32", "POSIX terminal settings")
    def test_terminal_flow_control_is_restored_if_screen_fails(self):
        import pty
        import termios

        master, slave = pty.openpty()
        self.addCleanup(os.close, master)
        self.addCleanup(os.close, slave)
        with os.fdopen(os.dup(slave)) as stream, patch.object(launcher.sys, "stdin", stream):
            original = termios.tcgetattr(slave)
            with (
                patch.object(launcher, "screen_executable", return_value="/modern/screen"),
                patch.object(launcher, "_reset_mouse_tracking"),
                patch.object(launcher.subprocess, "call", side_effect=OSError("Screen failed")),
                self.assertRaisesRegex(OSError, "Screen failed"),
            ):
                launcher.run([])
            self.assertEqual(termios.tcgetattr(slave), original)

    def test_one_shot_commands_do_not_require_screen_or_reset_terminal_modes(self):
        with (
            patch("autohunt.__main__.run") as cli,
            patch.object(launcher, "screen_executable") as find,
            patch.object(launcher, "_reset_mouse_tracking") as reset,
        ):
            launcher.run(["whoami", "--json"])
        cli.assert_called_once_with(["whoami", "--json"])
        find.assert_not_called()
        reset.assert_not_called()

    def test_stale_mouse_modes_reset_only_on_terminal_output(self):
        stream = io.StringIO()
        stream.isatty = Mock(return_value=False)
        with patch.object(launcher.sys, "stdout", stream):
            launcher._reset_mouse_tracking()
            self.assertEqual(stream.getvalue(), "")
            stream.isatty.return_value = True
            launcher._reset_mouse_tracking()
        self.assertIn("\x1b[?1000l", stream.getvalue())
        self.assertIn("\x1b[?1006l", stream.getvalue())
