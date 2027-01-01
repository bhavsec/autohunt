"""Report real BBOT module setup outcomes without changing setup behavior."""

import os
import re
from collections.abc import Mapping, Sequence


def install_audit(scan, emit):
    from bbot.modules.base import BaseModule

    original = BaseModule._setup
    outcomes = {}
    secrets = set()

    def collect(value, sensitive=False):
        if isinstance(value, Mapping):
            for key, item in value.items():
                collect(
                    item,
                    sensitive
                    or bool(
                        re.search(
                            r"key|token|password|secret|authorization|cookie",
                            str(key),
                            re.I,
                        )
                    ),
                )
        elif isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
            for item in value:
                collect(item, sensitive)
        elif sensitive and isinstance(value, str) and len(value) >= 4:
            secrets.add(value)

    collect(scan.config)
    collect(dict(os.environ))

    async def setup(module, *args, **kwargs):
        result = await original(module, *args, **kwargs)
        if module.scan is scan:
            _, status, message = result
            message = str(message)
            for value in sorted(secrets, key=len, reverse=True):
                message = message.replace(value, "[redacted]")
            message = re.sub(r"https?://\S+", "[source-url]", message)
            state = (
                "ready"
                if status is True
                else "needs-configuration"
                if status is None
                else "failed"
            )
            report = {
                "name": module.name,
                "status": state,
                "reason": message[:1000],
                "type": module._type,
            }
            outcomes[module.name] = report
            emit({"module_setup": report})
        return result

    BaseModule._setup = setup
    return outcomes
