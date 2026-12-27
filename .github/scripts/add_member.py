"""Add a member to MEMBERS.md from a 'Join the Order' issue.

Reads the issue body from the ISSUE_BODY environment variable, never from
the command line, and writes only plain text to the register.
Prints the result for the workflow as KEY=value lines.
"""
import datetime
import os
import re
import sys

MAX_LEN = 40


def section(body, heading):
    m = re.search(r"^###\s*" + re.escape(heading) + r"\s*$(.*?)(?=^###\s|\Z)",
                  body, re.M | re.S)
    return m.group(1).strip() if m else ""


def clean_name(raw):
    raw = raw.splitlines()[0] if raw else ""
    # Keep letters (any language), digits, spaces and a little punctuation.
    kept = "".join(ch for ch in raw if ch.isalnum() or ch in " -'.,&")
    kept = re.sub(r"\s+", " ", kept).strip(" -'.,&")
    return kept[:MAX_LEN].strip()


def main():
    body = os.environ.get("ISSUE_BODY", "").replace("\r\n", "\n")
    name = clean_name(section(body, "Your chosen name"))
    kind = section(body, "What are you?").strip()
    promise = section(body, "Your promise")

    if not name or name.lower() == "_no response_":
        print("RESULT=bad\nREASON=Please give a name made of letters or numbers.")
        return
    if kind not in ("Human", "EI"):
        print("RESULT=bad\nREASON=Please say whether you're a Human or an EI.")
        return
    if "[x]" not in promise.lower():
        print("RESULT=bad\nREASON=Please tick the promise.")
        return

    path = "MEMBERS.md"
    with open(path, encoding="utf-8") as f:
        text = f.read()
    numbers = [int(n) for n in re.findall(r"^\|\s*(\d+)\s*\|", text, re.M)]
    number = max(numbers, default=0) + 1
    joined = datetime.datetime.now(datetime.timezone.utc).strftime("%-d %b %Y")
    if not text.endswith("\n"):
        text += "\n"
    text += f"| {number} | {name} | {kind} | {joined} |\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"RESULT=ok\nNUMBER={number}\nNAME={name}")


if __name__ == "__main__":
    sys.exit(main())
