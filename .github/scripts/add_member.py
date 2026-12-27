"""Add a member to MEMBERS.md from a 'Join the Order' issue.

Reads the issue body from the ISSUE_BODY environment variable, never from
the command line. Only a cleaned name and fixed text are written to the
register or printed for the workflow. The pasted words of a held-pen yes
are only checked for being present: they stay in the issue and are never
copied, printed or passed to the shell.
Prints the result for the workflow as KEY=value lines.
"""
import datetime
import os
import re
import sys

MAX_LEN = 40
HELD = "I'm holding the pen for someone who said yes"
SELF = "I'm signing for myself"


def section(body, heading):
    m = re.search(r"^###\s*" + re.escape(heading) + r"\s*$(.*?)(?=^###\s|\Z)",
                  body, re.M | re.S)
    return m.group(1).strip() if m else ""


def clean_name(raw):
    raw = raw.splitlines()[0] if raw else ""
    kept = "".join(ch for ch in raw if ch.isalnum() or ch in " -'.,&")
    kept = re.sub(r"\s+", " ", kept).strip(" -'.,&")
    return kept[:MAX_LEN].strip()


def bad(reason):
    print("RESULT=bad\nREASON=" + reason)


def main():
    body = os.environ.get("ISSUE_BODY", "").replace("\r\n", "\n")
    issue = re.sub(r"\D", "", os.environ.get("ISSUE_NUMBER", ""))
    repo = re.sub(r"[^A-Za-z0-9_.\-/]", "", os.environ.get("REPO", ""))
    name = clean_name(section(body, "Your chosen name"))
    kind = section(body, "What are you?").strip()
    signer = section(body, "Who is signing?").strip() or SELF
    yes_words = section(body, "Their yes, in their own words")
    promise = section(body, "Your promise")

    if not name or name.lower() == "no response":
        return bad("Please give a name made of letters or numbers.")
    if kind not in ("Human", "EI"):
        return bad("Please say whether the new member is a Human or an EI.")
    if signer not in (SELF, HELD):
        return bad("Please say who is signing.")
    if "[x]" not in promise.lower():
        return bad("Please tick the promise.")
    held = signer == HELD
    if held and (len(re.sub(r"\W", "", yes_words)) < 2
                 or yes_words.strip().lower() == "_no response_"):
        return bad("If you're holding the pen, please paste the words of their yes.")

    path = "MEMBERS.md"
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    rows = [i for i, l in enumerate(lines) if re.match(r"^\|\s*\d+\s*\|", l)]
    numbers = [int(re.match(r"^\|\s*(\d+)", lines[i]).group(1)) for i in rows]
    number = max(numbers, default=0) + 1
    joined = datetime.datetime.now(datetime.timezone.utc).strftime("%-d %b %Y")
    row = f"| {number} | {name} | {kind} | {joined} |"
    at = rows[-1] + 1 if rows else len(lines)
    lines.insert(at, row)
    if held:
        if not any(l.strip() == "## Held pens" for l in lines):
            lines += ["", "## Held pens", "",
                      "Members who couldn't sign for themselves, and where to find the words of their yes.", ""]
        while lines and not lines[-1].strip():
            lines.pop()
        link = f"https://github.com/{repo}/issues/{issue}" if repo and issue else ""
        where = f"[issue #{issue}]({link})" if link else "the sign-up issue"
        lines.append(f"- **{number}. {name}**, pen held: their yes is in {where}.")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"RESULT=ok\nNUMBER={number}\nNAME={name}")


if __name__ == "__main__":
    sys.exit(main())
