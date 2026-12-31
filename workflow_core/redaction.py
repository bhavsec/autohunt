"""Credential redaction for logs, telemetry and user-submitted text.

Subprocess-backed tools (the network-ops capability in particular) pass
passwords, NT hashes, Kerberos keys, and identity strings as command-line
arguments. Those values would otherwise reach durable sinks: process logs, the
full command string, the tool-call arguments recorded on trace spans, and
bug-report text. The helpers here mask the secrets before they hit any of those.

This module is the single source of truth for "what is a secret". The SDK uses
it for traces, agent events, process logs and diagnostics bundles, and the API
uses it for bug-report text. Free text (:func:`redact_text`) is masked more
cautiously than a command string, so prose that names a credential stays
readable. It is pure: standard library only, no I/O.

- :func:`redact_values` is value-based: given the secret strings themselves, it
  masks every occurrence anywhere in a command line. The log path has the real
  values (threaded into ``execute(secrets=...)``) and uses this.
- :func:`redact_arguments` / :func:`redact_tool_arguments` mask tool-call
  arguments for the trace path, which only has the arguments — no per-call
  values. At every depth they mask any value whose key names a credential
  (:func:`is_secret_arg_name`). Lists are scrubbed as argument lists
  (:func:`redact_command_tokens`). Strings under a command key (``cmd``,
  ``command``, ...) are scrubbed as shell commands
  (:func:`redact_command_string`); every other string is scrubbed as text, which
  masks a credential value in place and never removes surrounding content.
- :func:`redact_credential_patterns` masks credentials recognisable by shape
  alone — ``Authorization``/``Bearer`` values, ``password=...`` style
  assignments, well-known token prefixes, PEM private keys, URL userinfo. Every
  string scrub ends with it.
- :func:`redact_text` is the free-text scrub (flag values plus the shape
  patterns); diagnostics bundles and bug-report text go through it.

A credential flag is one in :data:`_TRACE_SCRUB_FLAGS` or one whose name is a
credential name (``--token``, ``--api-key``). Redaction covers only what a
credential can be identified by — a name, a flag, an assignment or a known
shape. It does not catch a secret passed positionally or behind an overloaded
flag like ``-p`` (ports vs password); the log path, which has the real values,
covers those.
"""

import re
import typing as t

REDACTED: str = "***"  # placeholder token, not a credential

# Argument names (exact, case-insensitive, separators normalised to ``_``) whose
# value is a credential but whose name carries no generic secret term.
# ``add_computer`` holds ``"NAME PASSWORD"``; ``kerberos`` holds a ccache path or
# (when 32/64 hex) an AES key — masking the path too is harmless and keeps the
# AES case covered.
_SECRET_ARGUMENT_NAMES: frozenset[str] = frozenset(
    {
        "hash",
        "nt_hash",
        "nthash",
        "ntlm",
        "ntlm_hash",
        "aes_key",
        "aeskey",
        "kerberos",
        "newpass",
        "altpass",
        "althash",
        "computer_pass",
        "add_computer",
        "credential",
        "credentials",
    }
)

# Substrings that make an argument name a credential regardless of prefix, so
# future ``*_password`` / ``*_hashes`` parameters are covered without editing
# this module. Kept to unambiguous stems to avoid masking unrelated tools'
# arguments platform-wide — e.g. not ``pfx`` (would mask a ``pfx_file`` path;
# ``pfx_password`` is already covered by ``password``).
_SECRET_NAME_SUBSTRINGS: tuple[str, ...] = ("password", "passwd", "hashes")

# Names that match a rule here but are not credentials.
_NON_SECRET_ARGUMENT_NAMES: frozenset[str] = frozenset({"dump_hashes", "no_pass"})

# Final name segments (after splitting on separators and camelCase) that make an
# argument name a credential: ``access_token``, ``client_secret``, ``DB_PASS``.
# Only the *last* segment counts, so a name that is merely about the thing stays
# visible — ``token_count`` (a usage field), ``shadow_credentials`` (an attack
# technique), ``hash_file`` (a path).
_SECRET_LAST_SEGMENTS: frozenset[str] = frozenset(
    {
        "token",
        "secret",
        "secrets",
        "authorization",
        "cookie",
        "cookies",
        "passphrase",
        "pass",
        "pwd",
    }
)

# Final two-segment pairs that name a credential. ``key`` and ``tokens`` alone
# are too broad (``sort_key``; ``max_tokens``, ``total_tokens``), so they count
# only after a qualifier that makes them one.
_KEY_QUALIFIERS: tuple[str, ...] = (
    "api",
    "access",
    "secret",
    "private",
    "client",
    "master",
    "ssh",
    "signing",
    "encryption",
    "subscription",
)
_TOKEN_QUALIFIERS: tuple[str, ...] = ("access", "refresh", "id", "auth", "bearer", "api", "session")
_SECRET_LAST_SEGMENT_PAIRS: frozenset[tuple[str, str]] = frozenset(
    [(qualifier, key) for qualifier in _KEY_QUALIFIERS for key in ("key", "keys")]
    + [(qualifier, "tokens") for qualifier in _TOKEN_QUALIFIERS]
    + [("token", "value"), ("secret", "value"), ("key", "pem")]
)

# A name ending in ``token`` after one of these is a public pagination cursor,
# not a credential: ``page_token``, ``next_page_token``, ``continuation_token``.
_NON_SECRET_TOKEN_PREFIXES: frozenset[str] = frozenset(
    {"page", "next", "continuation", "cursor", "pagination"}
)

# Single generic words that name a credential in a ``name=value`` / ``name:
# value`` pair (``token=...``, ``key='...'``) but are ordinary prose otherwise
# (``token: count exceeded``). In a string pair they are masked only when the
# value is a quoted or bracketed literal, not a bare word.
_ASSIGNMENT_BARE_NAMES: frozenset[str] = frozenset({"token", "key"})

# Endings of a name with its separators removed, for glued-together spellings
# (``authtoken``, ``clientsecret``) and acronym runs camelCase cannot split
# (``XAPIKey``).
_SECRET_COMPACT_SUFFIXES: tuple[str, ...] = (
    "apikey",
    "accesskey",
    "secretkey",
    "privatekey",
    "accesstoken",
    "refreshtoken",
    "authtoken",
    "clientsecret",
)

# camelCase word boundaries: ``accessToken`` → ``access|Token`` and, for a
# leading acronym, ``OpenAIApiKey`` → ``Open|AI|Api|Key``. An all-caps name like
# ``AES_KEY`` has neither boundary and is split only on its separators.
_CAMEL_BOUNDARY = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")
_NAME_SEPARATORS = re.compile(r"[\s._-]+")

# Credential flags masked by spelling, for names the name rules do not cover
# (``-pw``, ``-aes``, ``-nthash``). Deliberately excludes the short, overloaded
# flags ``-p`` and ``-H`` (``-p`` is ports for nmap, ``-H`` is a host for other
# tools) — masking those globally would corrupt non-credential traces across
# every tool. A cleartext password passed as ``-p`` inside an opaque arg list is
# therefore NOT masked on the trace span (it is still masked in logs by the
# tool, which knows its own flags); the durable fix is to give those tools named
# credential parameters so name-based redaction covers them.
_TRACE_SCRUB_FLAGS: frozenset[str] = frozenset(
    {
        "-pw",
        "--pw",
        "-password",
        "--password",
        "-hashes",
        "--hashes",
        "-nthash",
        "--nt-hash",
        "-aes",
        "-aesKey",
        "--aesKey",
        "--aes-key",
        "--aeskey",
        "-pfx-password",
        "--pfx-password",
    }
)

# Argument keys whose string value is a shell command rather than text. ``code``
# (the python tool's source) is lexed the same way: it carries quoted argv
# credentials that text scrubbing would miss.
_COMMAND_ARGUMENT_NAMES: frozenset[str] = frozenset(
    {"cmd", "command", "commands", "script", "code", "args"}
)

# A flag starting a word — whitespace, punctuation or an opening quote before it,
# never a letter, digit or ``-``. ``_FLAG_WORD_RE`` is the same shape with no
# lookbehind, to test whether a value is itself a flag.
_FLAG_SITE = re.compile(r"(?<![\w-])(-{1,2}[A-Za-z][\w-]*)")
_FLAG_WORD_RE = re.compile(r"-{1,2}[A-Za-z][\w-]*")
_INLINE_SPACE = re.compile(r"[ \t]+")
# Between a flag and its value in a command: whitespace, a ``\``-newline
# continuation, or a ``,`` that separates argv-list elements (``['--password',
# 'secret']``), so a credential in a quoted argv literal is still reached.
_COMMAND_SEPARATOR = re.compile(r"(?:[ \t,]|\\\n)+")
# One value in text: a quoted span on one line, or a run up to whitespace, a
# quote, a backtick, or a value separator (so ``--password x`` inside inline code
# keeps its fence and a trailing ``,`` stays out of the value).
_TEXT_VALUE = re.compile(r"\"[^\"\n]*\"|'[^'\n]*'|[^\s`'\",;]+")

# Nesting depth past which a tool-call argument is masked whole instead of
# walked. Real tool schemas nest a few levels; the cap keeps a pathological
# payload from exhausting the stack and fails closed rather than passing it on.
_MAX_REDACTION_DEPTH = 32

# A ``name=value`` / ``name: value`` pair is found by scanning to each ``=``/``:``
# and reading the name backwards over these characters (linear time, no
# backtracking); whether the name is a credential is decided by the shared name
# rules, not a second hardcoded list.
_SEPARATOR_RE = re.compile(r"[=:]")
_NAME_CHARS: frozenset[str] = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_.-"
)
_BEARER_RE = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+")
_KNOWN_TOKEN_RE = re.compile(
    r"\b(?:sk-[A-Za-z0-9_-]{12,}|dn_[A-Za-z0-9_-]{12,}|gsk_[A-Za-z0-9_-]{12,}|"
    r"ghp_[A-Za-z0-9]{12,}|github_pat_[A-Za-z0-9_]{12,}|"
    r"xox[baprs]-[A-Za-z0-9-]{12,}|"
    r"(?:AKIA|ASIA)[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|"
    r"(?<![\w-])eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+)\b"
)
# Pair values: a ``Bearer`` scheme before an ``=`` value, the characters that end
# an unquoted value, and the header values masked whole after ``:`` — an auth
# scheme (``Authorization: Basic ...``) or a cookie pair (``Cookie: sid=...``).
# Anything else after ``Authorization:`` / ``Cookie:`` is prose (``Cookie: banner
# never dismisses``) and gets the one-token rule.
_BEARER_PREFIX_RE = re.compile(r"(?i)bearer[ \t]+")
_VALUE_STOPS = " \t\n,;}]&"
_HEADER_LAST_SEGMENTS: frozenset[str] = frozenset({"authorization", "cookie", "cookies"})
_AUTH_SCHEME_RE = re.compile(
    r"(?i)(?:basic|bearer|digest|negotiate|ntlm|token|aws4-hmac-sha256|apikey)[ \t]"
)
_COOKIE_PAIR_RE = re.compile(r"[^\s=;,\"']{1,128}=")
# PEM private-key blocks. Found by searching for each marker rather than one
# ``BEGIN.*?END`` pattern, so text with many BEGIN markers and no END stays
# linear; the label run is bounded for the same reason.
_PEM_BEGIN_RE = re.compile(r"-----BEGIN [A-Z ]{0,40}PRIVATE KEY-----")
_PEM_END_RE = re.compile(r"-----END [A-Z ]{0,40}PRIVATE KEY-----")
# Match through the last @ in the authority, without consuming the path/query/
# fragment. The scheme length is bounded so a long hyphen/dot run with no
# ``://`` cannot make matching quadratic; the pass is also gated on ``://``.
_URL_CREDENTIAL_RE = re.compile(
    r"""(?i)(\b[a-z][a-z0-9+.-]{0,30}://[^\s/:@'"<>]*:)([^\s/?#'"<>]+)(@)"""
)

# Shell lexing contexts for :func:`_command_contexts`.
_CODE, _QUOTED, _COMMENT, _HEREDOC = 0, 1, 2, 3
_HEREDOC_START = re.compile(r"(?<!<)<<-?[ \t]*(['\"]?)([A-Za-z_]\w*)\1")
_WORD_BREAKS: frozenset[str] = frozenset(";&|()<>`")


def _name_segments(name: str) -> list[str]:
    split = _NAME_SEPARATORS.split(_CAMEL_BOUNDARY.sub("_", name).lower())
    return [segment for segment in split if segment]


def _is_pagination_cursor(segments: list[str]) -> bool:
    return (
        len(segments) >= 2
        and segments[-1] == "token"
        and segments[-2] in _NON_SECRET_TOKEN_PREFIXES
    )


def is_secret_arg_name(name: object) -> bool:
    """Whether a tool-call argument *name* denotes a credential value."""
    if not isinstance(name, str):
        return False
    return _is_secret_name(name, _name_segments(name))


def _is_secret_name(name: str, segments: list[str]) -> bool:
    if not segments:
        return False
    low = name.lower()
    normalized = "_".join(segments)
    if low in _NON_SECRET_ARGUMENT_NAMES or normalized in _NON_SECRET_ARGUMENT_NAMES:
        return False
    if low in _SECRET_ARGUMENT_NAMES or normalized in _SECRET_ARGUMENT_NAMES:
        return True
    if any(token in low for token in _SECRET_NAME_SUBSTRINGS):
        return True
    if _is_pagination_cursor(segments):
        return False
    if segments[-1] in _SECRET_LAST_SEGMENTS:
        return True
    if tuple(segments[-2:]) in _SECRET_LAST_SEGMENT_PAIRS:
        return True
    return "".join(segments).endswith(_SECRET_COMPACT_SUFFIXES)


def _is_secret_flag(flag: str) -> bool:
    if flag in _TRACE_SCRUB_FLAGS:
        return True
    name = flag.lstrip("-")
    return flag.startswith("-") and len(name) > 1 and is_secret_arg_name(name)


def _starts_with_flag(text: str, pos: int) -> bool:
    """Whether a flag token starts at *pos* (so it is not a value to mask)."""
    match = _FLAG_WORD_RE.match(text, pos)
    return bool(match) and (match.end() >= len(text) or text[match.end()] in " \t\n=")


def _assignment_name(text: str, sep: int, floor: int) -> tuple[str, int, bool] | None:
    """Read the ``name`` immediately left of the ``=``/``:`` at *sep*.

    Returns the name (without a wrapping quote), the index it starts at, and
    whether a closing quote wrapped it (``"api_key":``). ``None`` when there is
    no name there. Linear in the name length, so scanning every separator in a
    string is linear overall.
    """
    end = sep
    while end > floor and text[end - 1] in " \t":
        end -= 1
    quoted_wrapped = False
    if end > floor and text[end - 1] in "\"'":
        end -= 1
        quoted_wrapped = True
    name_end = end
    start = end
    while start > floor and text[start - 1] in _NAME_CHARS:
        start -= 1
    if start == name_end:
        return None
    return text[start:name_end], start, quoted_wrapped


def _is_secret_pair_name(name: str, segments: list[str]) -> bool:
    """Whether a ``name=value`` / ``name: value`` pair in a string is a credential.

    Broader than :func:`is_secret_arg_name` (which governs tool-call *keys* and
    flags, and stays narrow so argument names like ``sort_key`` keep their value
    in traces): any ``<word>_key`` / ``<word>_token`` assignment in a string —
    ``stripe_key=``, ``session_token=`` — is treated as a credential, since in a
    command or a diagnostics dump that shape almost always carries a secret.
    Pagination cursors (``page_token=``) stay visible here as they do as keys.
    """
    if _is_secret_name(name, segments):
        return True
    if len(segments) < 2 or _is_pagination_cursor(segments):
        return False
    return segments[-1] in ("key", "token")


def _token_end(text: str, start: int, stops: str) -> int:
    j = start
    while j < len(text) and text[j] not in stops:
        j += 1
    return j


def _assignment_value_end(
    text: str,
    value_start: int,
    name: str,
    sep_char: str,
    name_quoted: bool,
    preceding: str,
    placeholders: tuple[str, ...],
) -> int | None:
    """Index where a credential assignment's value ends, or ``None`` to skip it.

    A quoted value is masked as its quoted span. Otherwise ``=`` masks one token
    (with a ``Bearer`` scheme in front of it), and ``:`` masks a whole bracketed
    structure, a header value with an auth scheme or cookie pairs up to the next
    quote or newline (``Authorization: Basic xxx``), or else one token that looks
    like a credential — so ``Change password: form throws a 500`` stays prose. A
    quote right after ``=`` that closes the name's own quoting (``grep
    'password='``) is an empty value, not a credential, so it is left alone. A
    value that is already one of *placeholders* is left alone, so redacting twice is the
    same as redacting once.
    """
    segments = _name_segments(name)
    bare = "_".join(segments) in _ASSIGNMENT_BARE_NAMES
    if not (_is_secret_pair_name(name, segments) or bare):
        return None
    if text.startswith(placeholders, value_start):
        return None
    quoted = value_start < len(text) and text[value_start] in "\"'"
    # A bare generic name in prose (``token: count``) is only a credential when
    # the colon value is a quoted or bracketed literal; an explicit ``token=``
    # assignment always is.
    if (
        bare
        and sep_char == ":"
        and not (quoted or (value_start < len(text) and text[value_start] in "[{"))
    ):
        return None
    if quoted:
        quote = text[value_start]
        if not name_quoted and preceding == quote:
            return None  # the quote closes ``'name='``; the value is empty
        j = value_start + 1
        while j < len(text) and text[j] not in (quote, "\n"):
            j += 2 if text[j] == "\\" else 1
        return min(j + 1, len(text))
    if sep_char == "=":
        scheme = _BEARER_PREFIX_RE.match(text, value_start)
        token_start = scheme.end() if scheme else value_start
        j = _token_end(text, token_start, _VALUE_STOPS)
        return j if j > token_start else None
    if value_start < len(text) and text[value_start] in "[{":
        return _line_end(text, value_start)
    if segments[-1] in _HEADER_LAST_SEGMENTS and (
        _AUTH_SCHEME_RE.match(text, value_start)
        or (segments[-1] != "authorization" and _COOKIE_PAIR_RE.match(text, value_start))
    ):
        j = _token_end(text, value_start, "\"'\n")
        return j if j > value_start else None
    j = _token_end(text, value_start, _VALUE_STOPS + "\"'")
    if j == value_start or not _looks_like_secret_value(text[value_start:j]):
        return None
    return j


def _skip_inline_space(text: str, pos: int) -> int:
    while pos < len(text) and text[pos] in " \t":
        pos += 1
    return pos


def _redact_private_keys(text: str, placeholder: str) -> str:
    """Replace each PEM private-key block, BEGIN through END marker, with *placeholder*.

    A block with no END marker (a truncated paste) is masked to the end of the text.
    """
    if "PRIVATE KEY-----" not in text:
        return text
    out: list[str] = []
    pos = 0
    while True:
        begin = _PEM_BEGIN_RE.search(text, pos)
        if begin is None:
            break
        out.append(text[pos : begin.start()])
        end = _PEM_END_RE.search(text, begin.end())
        if end is None:
            out.append(placeholder)
            return "".join(out)
        out.append(placeholder)
        pos = end.end()
    out.append(text[pos:])
    return "".join(out)


def redact_credential_patterns(
    text: str, placeholder: str = REDACTED, private_key_placeholder: str | None = None
) -> str:
    """Mask credentials recognisable by shape alone in *text*.

    Covers PEM private-key blocks (replaced with *private_key_placeholder*, or
    *placeholder* when it is ``None``), ``name=value`` / ``name: value`` pairs
    whose name is a credential (:func:`_is_secret_pair_name` — the tool-argument
    rule plus any ``<word>_key`` / ``<word>_token``), ``Authorization`` /
    ``Cookie`` header values, ``Bearer`` values, well-known token formats
    (``sk-``, ``ghp_``, ``xox*``, AWS ``AKIA``/``ASIA``, Google ``AIza``, JWTs,
    ...), and the password in URL userinfo. Everything else is replaced with
    *placeholder*.
    """
    text = _redact_private_keys(text, private_key_placeholder or placeholder)
    placeholders = (placeholder, private_key_placeholder or placeholder)
    out: list[str] = []
    copied_to = 0
    for sep_match in _SEPARATOR_RE.finditer(text):
        sep = sep_match.start()
        if sep < copied_to:
            continue
        found = _assignment_name(text, sep, copied_to)
        if found is None:
            continue
        name, name_start, name_quoted = found
        value_start = _skip_inline_space(text, sep + 1)
        if sep_match.group() == ":" and text.startswith("\n", value_start):
            value_start = _skip_inline_space(text, value_start + 1)  # YAML-style ``name:\n  value``
        preceding = text[name_start - 1] if name_start > 0 else ""
        value_end = _assignment_value_end(
            text, value_start, name, sep_match.group(), name_quoted, preceding, placeholders
        )
        if value_end is None or value_end <= value_start:
            continue
        out.append(text[copied_to:value_start])
        out.append(placeholder)
        copied_to = value_end
    text = "".join([*out, text[copied_to:]])

    text = _BEARER_RE.sub(f"Bearer {placeholder}", text)
    text = _KNOWN_TOKEN_RE.sub(placeholder, text)
    if "://" in text:
        text = _URL_CREDENTIAL_RE.sub(
            lambda match: f"{match.group(1)}{placeholder}{match.group(3)}", text
        )
    return text


def redact_command_tokens(tokens: t.Sequence[t.Any]) -> list[t.Any]:
    """Mask the value of any credential flag or assignment in an argument list.

    Used to scrub an opaque argument list before it reaches a trace span. Masks
    the token following a credential flag, the value part of a
    ``<flag>=<value>`` token, and the value part of a ``NAME=<value>`` token
    whose name is a credential name (``PGPASSWORD=...``); each keeps its
    ``<flag>=`` / ``NAME=`` prefix. Other tokens are preserved so non-credential
    arguments (port lists, module options) keep their trace fidelity.
    A credential flag that takes a value (``--password x``) masks the next
    token, unless that token is itself a flag — then the first flag was a switch
    (``--ask-pass --password x``) and masking its "value" would hide the real
    credential flag and leak the password behind it. A non-string next token is
    masked and still consumed, so a stray element cannot shield a secret. This
    runs for every tool, so it cannot assume the list is credential-bearing.
    """
    out: list[t.Any] = []
    i = 0
    while i < len(tokens):
        token = tokens[i]
        if isinstance(token, str):
            name, sep, _ = token.partition("=")
            if not sep and _is_secret_flag(token):
                out.append(token)
                nxt = tokens[i + 1] if i + 1 < len(tokens) else None
                if isinstance(nxt, str) and _FLAG_WORD_RE.fullmatch(nxt):
                    i += 1  # switch flag: the next flag is not its value
                    continue
                if i + 1 < len(tokens):
                    out.append(REDACTED)
                    i += 2
                    continue
                i += 1
                continue
            if sep and (
                _is_secret_flag(name) or (not name.startswith("-") and is_secret_arg_name(name))
            ):
                out.append(f"{name}={REDACTED}")
                i += 1
                continue
        out.append(token)
        i += 1
    return out


def _shell_step(text: str, i: int, quote: str | None) -> tuple[int, str | None]:
    """Advance one lexical unit through *text* under POSIX shell quoting.

    *quote* is the open quote at *i*: ``None``, ``'``, ``"`` or ``$'``. Returns
    the next index and the quote open there. A backslash escape is one unit,
    except inside single quotes where backslash is literal.
    """
    ch = text[i]
    if quote is None:
        if ch == "\\":
            return i + 2, None
        if text.startswith("$'", i):
            return i + 2, "$'"
        if ch in "'\"":
            return i + 1, ch
        return i + 1, None
    if quote == "'":
        return i + 1, None if ch == "'" else quote
    if ch == "\\":
        return i + 2, quote
    return i + 1, None if ch == quote[-1] else quote


def _line_end(text: str, i: int) -> int:
    end = text.find("\n", i)
    return len(text) if end == -1 else end


def _logical_line_end(text: str, i: int) -> int:
    """End of the line containing *i*, following ``\\``-newline continuations."""
    end = _line_end(text, i)
    while end < len(text) and end > 0 and text[end - 1] == "\\":
        end = _line_end(text, end + 1)
    return end


def _skip_heredoc_bodies(
    text: str, i: int, heredocs: list[tuple[str, bool]], ctx: bytearray
) -> int:
    """Mark the heredoc bodies starting at *i*; return the index after them."""
    n = len(text)
    for delimiter, strip_tabs in heredocs:
        while i < n:
            end = _line_end(text, i)
            line = text[i:end]
            if (line.lstrip("\t") if strip_tabs else line) == delimiter:
                i = min(end + 1, n)
                break
            ctx[i : min(end + 1, n)] = bytes([_HEREDOC]) * (min(end + 1, n) - i)
            i = end + 1
    return min(i, n)


def _command_contexts(text: str) -> bytearray:
    """Classify every character of a shell command by lexical context.

    Each index holds the context the shell is in when it reads that character:
    code, inside a quote, a ``#`` comment, or a heredoc body. Comments and
    heredoc bodies are not lexed for quotes, so an apostrophe in ``# don't`` or
    in a heredoc line does not change how the rest of the command is read.
    """
    n = len(text)
    ctx = bytearray(n)
    quote: str | None = None
    heredocs: list[tuple[str, bool]] = []
    word_start = True
    i = 0
    while i < n:
        ch = text[i]
        if quote is None:
            if ch == "\n" and heredocs:
                i = _skip_heredoc_bodies(text, i + 1, heredocs, ctx)
                heredocs.clear()
                word_start = True
                continue
            if ch == "#" and word_start:
                end = _line_end(text, i)
                ctx[i:end] = bytes([_COMMENT]) * (end - i)
                i = end
                continue
            if ch == "<":
                heredoc = _HEREDOC_START.match(text, i)
                if heredoc:
                    heredocs.append((heredoc[2], text.startswith("<<-", i)))
                    i = heredoc.end()
                    word_start = False
                    continue
        nxt, next_quote = _shell_step(text, i, quote)
        nxt = min(nxt, n)
        if quote is not None:
            ctx[i:nxt] = bytes([_QUOTED]) * (nxt - i)
        word_start = quote is None and next_quote is None and (ch.isspace() or ch in _WORD_BREAKS)
        quote = next_quote
        i = nxt
    return ctx


def _shell_word_end(text: str, start: int) -> int:
    """End of the unquoted shell word starting at *start*; the string end if unterminated."""
    n = len(text)
    i = start
    quote: str | None = None
    while i < n:
        ch = text[i]
        if quote is None and (ch.isspace() or ch in _WORD_BREAKS):
            return i
        i, quote = _shell_step(text, i, quote)
    return n


def _quoted_flag_end(text: str, match: re.Match[str]) -> int:
    """Index after *match*'s flag, past its closing quote if it is quoted (``"--password"``)."""
    start, end = match.start(), match.end()
    if start > 0 and text[start - 1] in "'\"" and text.startswith(text[start - 1], end):
        return end + 1
    return end


def redact_command_string(command: str) -> str:
    """Mask credential values in a shell command string.

    Finds each credential flag (``--password x``, ``--api-key=x``) and credential
    assignment (``PGPASSWORD=x``), then masks its value by where it sits:

    - In code, the value is one shell word, so quoted and escaped passwords
      (``"a\\" b"``, ``'it'\\''s'``) are masked whole and the rest of the
      command is unchanged.
    - Inside an enclosing quote (``sh -c "... --password x"``) the inner
      command's quoting cannot be read reliably, so the mask fails closed to
      the end of the line.
    - In a comment or heredoc body the value is one word on that line.

    ``NAME=value`` assignments and ``name: value`` pairs (headers included) are
    then masked by :func:`redact_credential_patterns`, which runs last.
    """
    n = len(command)
    ctx: bytearray | None = None
    out: list[str] = []
    copied_to = 0
    for match in _FLAG_SITE.finditer(command):
        if match.start() < copied_to:
            continue  # inside a value already masked
        if not _is_secret_flag(match.group(1)):
            continue
        if ctx is None:
            ctx = _command_contexts(command)
        pos = _quoted_flag_end(command, match)
        site = ctx[match.start() - 1] if pos > match.end() else ctx[match.start()]
        if command.startswith("=", pos):
            pos += 1
        else:
            separator = _COMMAND_SEPARATOR.match(command, pos)
            if not separator:
                continue
            pos = separator.end()
        if pos >= n or _starts_with_flag(command, pos):
            continue  # a switch flag (``--ask-pass``): the next flag is not its value
        if site == _QUOTED:
            value_end = _logical_line_end(command, pos)
        else:
            value_end = _shell_word_end(command, pos)
            if site != _CODE:
                value_end = min(value_end, _line_end(command, pos))
        if value_end <= pos:
            continue
        out.append(command[copied_to:pos])
        out.append(REDACTED)
        copied_to = value_end
    out.append(command[copied_to:])
    return redact_credential_patterns("".join(out))


def _looks_like_secret_value(value: str) -> bool:
    """Whether a bare word in prose is a credential, not an ordinary word.

    Applies to the word after a credential flag and after ``password:``-style
    names. A credential has a character other than a letter (``hunter2``,
    ``p@ssword``), an uppercase letter past the first (``SuperSecret``), or
    unusual length; an English word like ``option`` or ``The`` has none, so
    masking it would hide prose, not a secret. An all-lowercase word secret
    (``password: letmein``) is therefore left visible in free text. Values in a
    command string are always masked; this gate is only for free text.
    """
    if not any(char.isalnum() for char in value):
        return False
    return not value.isalpha() or any(char.isupper() for char in value[1:]) or len(value) >= 20


def redact_text(
    text: str, placeholder: str = REDACTED, private_key_placeholder: str | None = None
) -> str:
    """Mask credential values in free text: prose, file contents, notes.

    Masks the word after a credential flag when it looks like a credential, then
    applies :func:`redact_credential_patterns` for ``name=value`` / ``name:
    value`` pairs and known shapes. Nothing outside a masked value is removed, so
    a report or thought that mentions ``--password`` keeps the rest of its text.
    Masked values are replaced with *placeholder* (PEM private keys with
    *private_key_placeholder* when given).
    """
    text = _redact_private_keys(text, private_key_placeholder or placeholder)
    n = len(text)
    out: list[str] = []
    copied_to = 0
    for match in _FLAG_SITE.finditer(text):
        if match.start() < copied_to:
            continue
        if not _is_secret_flag(match.group(1)):
            continue
        pos = _quoted_flag_end(text, match)
        if text.startswith("=", pos):
            pos += 1
        else:
            separator = _INLINE_SPACE.match(text, pos)
            if not separator:
                continue
            pos = separator.end()
        if pos >= n or _starts_with_flag(text, pos):
            continue
        if text.startswith((placeholder, private_key_placeholder or placeholder), pos):
            continue  # already masked
        value = _TEXT_VALUE.match(text, pos)
        if value is None:
            if text[pos] in "'\"":
                value_end = _line_end(text, pos)  # unterminated quote
            else:
                continue
        elif text[pos] in "'\"":
            value_end = value.end()  # quoted value is always masked
        else:
            trimmed = value.group().rstrip(".!?),:")
            if not trimmed or not _looks_like_secret_value(trimmed):
                continue
            value_end = pos + len(trimmed)
        out.append(text[copied_to:pos])
        out.append(placeholder)
        copied_to = value_end
    out.append(text[copied_to:])
    return redact_credential_patterns("".join(out), placeholder, private_key_placeholder)


def redact_values(text: str, secrets: t.Iterable[str] | None) -> str:
    """Mask every occurrence of each secret in *text*.

    Secrets that are empty or ``None`` are ignored. Longer secrets are replaced
    first so that a secret which contains another (e.g. a hash that embeds a
    shorter password) does not leave a fragment behind.
    """
    if not secrets:
        return text

    unique: set[str] = {s for s in secrets if s}
    ordered = sorted(unique, key=lambda secret: len(secret), reverse=True)
    redacted = text
    for secret in ordered:
        redacted = redacted.replace(secret, REDACTED)
    return redacted


def _redact_value(value: t.Any, depth: int, *, command: bool) -> t.Any:
    if isinstance(value, t.Mapping | list) and depth >= _MAX_REDACTION_DEPTH:
        return REDACTED
    if isinstance(value, t.Mapping):
        return _redact_mapping(value, depth + 1)
    if isinstance(value, list):
        return [
            _redact_value(item, depth + 1, command=command) for item in redact_command_tokens(value)
        ]
    if isinstance(value, str):
        return redact_command_string(value) if command else redact_text(value)
    return value


def _redact_mapping(arguments: t.Mapping[t.Any, t.Any], depth: int) -> dict[t.Any, t.Any]:
    redacted: dict[t.Any, t.Any] = {}
    for key, value in arguments.items():
        if is_secret_arg_name(key) and value not in (None, "", [], {}):
            redacted[key] = REDACTED
        else:
            is_command = isinstance(key, str) and key.lower() in _COMMAND_ARGUMENT_NAMES
            redacted[key] = _redact_value(value, depth, command=is_command)
    return redacted


def redact_arguments(arguments: t.Mapping[str, t.Any]) -> dict[str, t.Any]:
    """Return a copy of a tool-call argument map with credentials masked.

    A value is masked when its key names a credential, at any depth: keys of
    nested mappings, including mappings inside lists, follow the same rule, so
    ``{"headers": {"Authorization": ...}}`` is caught. Lists are scrubbed as
    argument lists, strings under a command key as shell commands, and other
    strings as text (see the module docstring). Non-secret arguments are
    preserved so traces stay useful for debugging. The input is not modified. A
    container nested deeper than any real tool schema is masked whole.
    """
    return _redact_mapping(arguments, 0)


def redact_tool_arguments(arguments: t.Any) -> t.Any:
    """Mask credentials in decoded tool-call arguments of any JSON shape.

    An object is redacted by :func:`redact_arguments`. A top-level list or
    string carries no key to say what it is, so it is treated as a command
    (argument list or shell string), which masks more rather than less.
    """
    if isinstance(arguments, t.Mapping):
        return redact_arguments(arguments)
    return _redact_value(arguments, 0, command=True)
