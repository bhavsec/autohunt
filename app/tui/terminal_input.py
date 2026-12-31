"""Keep binary legacy mouse reports separate from UTF-8 terminal text."""

import os
import select
from codecs import getincrementaldecoder

from textual._parser import ParseError
from textual._xterm_parser import XTermParser
from textual.drivers.linux_driver import LinuxDriver
from textual.message import Message


class TerminalInputDecoder:
    """Decode text incrementally while retaining all three X10 mouse bytes."""

    def __init__(self) -> None:
        self._utf8 = getincrementaldecoder("utf-8")(errors="replace")
        self._tail = b""
        self._mouse_bytes = 0
        self._paste = False

    def decode(self, data: bytes, *, final: bool = False) -> str:
        text: list[str] = []
        ordinary = bytearray()
        for byte in data:
            if self._mouse_bytes:
                if ordinary:
                    text.append(self._utf8.decode(bytes(ordinary)))
                    ordinary.clear()
                text.append(chr(byte))
                self._mouse_bytes -= 1
                continue
            ordinary.append(byte)
            self._tail = (self._tail + bytes([byte]))[-6:]
            if self._tail == b"\x1b[200~":
                self._paste = True
            elif self._tail == b"\x1b[201~":
                self._paste = False
            elif not self._paste and self._tail.endswith(b"\x1b[M"):
                self._mouse_bytes = 3
                self._tail = b""
        text.append(self._utf8.decode(bytes(ordinary), final=final))
        return "".join(text)


class TerminalInputParser(XTermParser):
    """Translate legacy cell coordinates into Textual's supported SGR format."""

    def __init__(self, debug: bool = False) -> None:
        super().__init__(debug)
        self._last_button = 0

    def parse_mouse_code(self, code: str) -> Message | None:
        legacy = code.startswith("\x1b[M") and len(code) == 6
        if not legacy:
            return super().parse_mouse_code(code)
        buttons, column, row = (ord(character) - 32 for character in code[3:])
        if buttons < 0 or column < 1 or row < 1:
            return None
        state = "M"
        if not buttons & (32 | 64):
            if buttons & 3 == 3:
                buttons = (buttons & ~3) | self._last_button
                state = "m"
            else:
                self._last_button = buttons & 3
        # Legacy reports always use cells, even after a terminal has offered
        # pixel coordinates for the modern protocol.
        pixels = self.mouse_pixels
        self.mouse_pixels = False
        try:
            return super().parse_mouse_code(f"\x1b[<{buttons};{column};{row}{state}")
        finally:
            self.mouse_pixels = pixels


class TerminalInputDriver(LinuxDriver):
    """Use Textual's renderer with a byte-aware terminal input reader."""

    def run_input_thread(self) -> None:
        decoder = TerminalInputDecoder()
        parser = TerminalInputParser(self._debug)

        def dispatch(text: str) -> None:
            if text:
                for message in parser.feed(text):
                    self.process_message(message)

        try:
            while not self.exit_event.is_set():
                readable, _, _ = select.select([self.fileno], [], [], 0.1)
                if readable:
                    data = os.read(self.fileno, 4096)
                    if not data:
                        break
                    dispatch(decoder.decode(data))
                for message in parser.tick():
                    self.process_message(message)
            dispatch(decoder.decode(b"", final=True))
        finally:
            try:
                list(parser.feed(""))
            except (EOFError, ParseError):
                pass
