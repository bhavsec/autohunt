"""Regression coverage for binary mouse coordinates in a UTF-8 terminal."""

import sys
import unittest

from textual import events

if sys.platform != "win32":
    from autohunt.app.tui.terminal_input import TerminalInputDecoder, TerminalInputParser


@unittest.skipIf(sys.platform == "win32", "POSIX terminal driver")
class TerminalInputTests(unittest.TestCase):
    def parse_chunks(self, chunks):
        decoder = TerminalInputDecoder()
        parser = TerminalInputParser()
        messages = []
        for chunk in chunks:
            text = decoder.decode(chunk)
            if text:
                messages.extend(parser.feed(text))
        return messages

    def test_screenshot_packet_and_unicode_typing_survive_every_read_boundary(self):
        packet = b"\x1b[M \xafB"
        data = packet + "éok".encode()
        for split in range(len(data) + 1):
            with self.subTest(split=split):
                messages = self.parse_chunks([data[:split], data[split:]])
                mouse = [
                    message for message in messages if isinstance(message, events.MouseDown)
                ]
                self.assertEqual([(event.x, event.y) for event in mouse], [(142, 33)])
                text = "".join(
                    event.character or ""
                    for event in messages if isinstance(event, events.Key)
                )
                self.assertEqual(text, "éok")

    def test_mouse_bytes_that_form_valid_utf8_do_not_swallow_the_next_key(self):
        messages = self.parse_chunks([b"\x1b[M \xc2\xa0", b"a"])
        self.assertIsInstance(messages[0], events.MouseDown)
        self.assertEqual((messages[0].x, messages[0].y), (161, 127))
        self.assertEqual(messages[1].character, "a")

    def test_legacy_release_and_wheel_use_mouse_events(self):
        messages = self.parse_chunks([b"\x1b[M !#\x1b[M#!#\x1b[M`!#"])
        self.assertIsInstance(messages[0], events.MouseDown)
        self.assertIsInstance(messages[1], events.MouseUp)
        self.assertEqual(messages[1].button, messages[0].button)
        self.assertIsInstance(messages[2], events.MouseScrollUp)

    def test_modern_mouse_reports_keep_wide_coordinates(self):
        messages = self.parse_chunks([b"\x1b[<0;380;34M", "🙂".encode()])
        self.assertIsInstance(messages[0], events.MouseDown)
        self.assertEqual((messages[0].x, messages[0].y), (379, 33))
        self.assertEqual(messages[1].character, "🙂")

    def test_bracketed_paste_keeps_literal_mouse_text_and_unicode(self):
        data = "\x1b[200~literal \x1b[M中文\x1b[201~".encode()
        for size in (1, 3, len(data)):
            decoder = TerminalInputDecoder()
            decoded = "".join(
                decoder.decode(data[index:index + size])
                for index in range(0, len(data), size)
            )
            self.assertEqual(decoded, data.decode())

    def test_malformed_text_recovers_and_later_utf8_still_decodes(self):
        decoder = TerminalInputDecoder()
        self.assertEqual(decoder.decode(b"bad\xaf"), "bad�")
        self.assertEqual(decoder.decode("中文".encode()), "中文")
