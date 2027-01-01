"""Convert actual resolver responses to BBOT's typed BlastDNS response shape."""


def blast_response(wire):
    import dns.flags
    import dns.message
    import dns.opcode
    import dns.rcode
    import dns.rdataclass
    import dns.rdatatype

    message = dns.message.from_wire(bytes.fromhex(wire))

    def records(section):
        result = []
        for rrset in section:
            kind = dns.rdatatype.to_text(rrset.rdtype)
            for item in rrset:
                text = item.to_text()
                targets = []
                if kind in {"A", "AAAA", "CNAME", "NS", "PTR"}:
                    targets = [(kind, text.rstrip("."))]
                elif kind in {"MX", "SRV"}:
                    targets = [
                        (
                            kind,
                            str(
                                getattr(item, "exchange", getattr(item, "target", ""))
                            ).rstrip("."),
                        )
                    ]
                result.append(
                    {
                        "name_labels": str(rrset.name),
                        "ttl": rrset.ttl,
                        "dns_class": dns.rdataclass.to_text(rrset.rdclass),
                        "rdata": {kind: text},
                        "text": text,
                        "targets": targets,
                    }
                )
        return result

    return {
        "header": {
            "id": message.id,
            "message_type": "Response",
            "op_code": dns.opcode.to_text(message.opcode()),
            "authoritative": bool(message.flags & dns.flags.AA),
            "truncation": bool(message.flags & dns.flags.TC),
            "recursion_desired": bool(message.flags & dns.flags.RD),
            "recursion_available": bool(message.flags & dns.flags.RA),
            "authentic_data": bool(message.flags & dns.flags.AD),
            "checking_disabled": bool(message.flags & dns.flags.CD),
            "response_code": {0: "NoError", 3: "NXDomain", 2: "ServFail"}.get(
                message.rcode(), dns.rcode.to_text(message.rcode())
            ),
            "query_count": len(message.question),
            "answer_count": sum(len(r) for r in message.answer),
            "name_server_count": sum(len(r) for r in message.authority),
            "additional_count": sum(len(r) for r in message.additional),
        },
        "queries": [
            {
                "name": str(q.name),
                "query_type": dns.rdatatype.to_text(q.rdtype),
                "query_class": dns.rdataclass.to_text(q.rdclass),
            }
            for q in message.question
        ],
        "answers": records(message.answer),
        "name_servers": records(message.authority),
        "additionals": records(message.additional),
    }
