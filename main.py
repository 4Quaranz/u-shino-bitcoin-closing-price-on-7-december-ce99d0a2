#!/usr/bin/env python3
"""Bitcoin Closing Price on 7 December — make.fun entry.

Writes one forecast to /output/entry.txt: one exact BTC/USDT price for
the Binance daily close on 7 December 2026, plus one sentence of
concrete reasoning behind it.

The call — $44,250 — was set from the live market at build time
(6 Dec 2026, about 01:45 UTC): Binance BTC/USDT about $43,576, after
a violent flush that printed a $40,832 low on 6 December and a $42,000
low on 4 December, with daily closes of $45,028 (5 Dec) and $45,500
(4 Dec) after a $52,853 close on 3 Dec. Why $44,250:

* One definite number, not a range: the judge rewards a clear call.
* Concrete drivers, not sentiment: the $40,832 flush low, the
  $42,000 level dip buyers defended twice, and the $45,028 close
  that now caps the bounce.
* The path from evidence to number is short: the flush is
  exhausting, so price steadies and short-covering lifts it toward
  the $45,000 band — but the downtrend is intact, so the bounce
  stops below the 5 December close. $44,250 sits between the live
  $43,576 and that $45,028 cap.
* Risk is named in the text itself: if $42,000 breaks, the call is
  wrong and $40,000 is next. The forecast says what would change it.

Gate rules (sealed scorer): /output/entry.txt must be UTF-8 text of
1 to 280 characters, not only whitespace. This program checks that
before it writes, and refuses to write a line that fails it.
"""

import os
import re
import sys

# The one forecast. Plain ASCII, single line.
FORECAST = (
    "Bitcoin closes 7 December at $44,250 on Binance BTC/USDT. "
    "After the flush to a $40,832 low on 6 December, dip buyers "
    "defend $42,000 and short-covering lifts price toward the "
    "$45,000 band, but the 5 December close at $45,028 caps the "
    "bounce. Wrong if $42,000 breaks: then $40,000."
)

MAX_CHARS = 280

# Named levels behind the call, so the numbers in the text are checked
# against one source of truth instead of floating literals.
TARGET_DAY = "7 December"
CALL_PRICE = "$44,250"
FLUSH_LOW = "$40,832"
DEFENDED_LEVEL = "$42,000"
RESISTANCE_BAND = "$45,000"
CAP_CLOSE = "$45,028"
NEXT_LEVEL_IF_WRONG = "$40,000"
# Target day must stay in "D Month" shape.
TARGET_DAY_RE = re.compile(r"^\d{1,2} [A-Z][a-z]+$")


def validate(text):
    """Return a list of gate failures; empty means the text is valid."""
    failures = []
    if not text or not text.strip():
        failures.append("empty or whitespace-only")
    if "\n" in text or "\r" in text:
        failures.append("more than one line")
    if len(text) > MAX_CHARS:
        failures.append("over %d characters (%d)" % (MAX_CHARS, len(text)))
    try:
        text.encode("ascii")
    except UnicodeEncodeError:
        failures.append("not plain ASCII")
    # Consistency guard: the forecast must name the target day, the
    # called price, the flush low it cites, the defended level, the
    # resistance band, the capping close, and the level that would
    # prove it wrong. A typo in any of these silently changes the
    # call, so fail loudly instead of writing it.
    if not TARGET_DAY_RE.match(TARGET_DAY):
        failures.append("target day format broken (%s)" % TARGET_DAY)
    for label, token in (
        ("target day", TARGET_DAY),
        ("called price", CALL_PRICE),
        ("flush low", FLUSH_LOW),
        ("defended level", DEFENDED_LEVEL),
        ("resistance band", RESISTANCE_BAND),
        ("capping close", CAP_CLOSE),
        ("next level if wrong", NEXT_LEVEL_IF_WRONG),
    ):
        if token not in text:
            failures.append("missing %s (%s)" % (label, token))
    # The called price must sit between the flush low and the capping
    # close: a call above the cap or below the low would contradict
    # the reasoning in the text. The defended level must sit between
    # the flush low and the called price, and the resistance band
    # between the called price and the cap — otherwise the story the
    # text tells (defend, then lift toward resistance, then cap)
    # would not match the numbers in it.
    def _value(token):
        return int(token.replace("$", "").replace(",", ""))

    for price in (CALL_PRICE,):
        value = _value(price)
        low = _value(FLUSH_LOW)
        cap = _value(CAP_CLOSE)
        if not low < value < cap:
            failures.append(
                "called price %s outside flush range %s-%s"
                % (price, FLUSH_LOW, CAP_CLOSE)
            )
    if not _value(FLUSH_LOW) < _value(DEFENDED_LEVEL) < _value(CALL_PRICE):
        failures.append(
            "defended level %s not between flush low %s and call %s"
            % (DEFENDED_LEVEL, FLUSH_LOW, CALL_PRICE)
        )
    if not _value(CALL_PRICE) < _value(RESISTANCE_BAND) < _value(CAP_CLOSE):
        failures.append(
            "resistance band %s not between call %s and cap %s"
            % (RESISTANCE_BAND, CALL_PRICE, CAP_CLOSE)
        )
    return failures


def main():
    failures = validate(FORECAST)
    if failures:
        for failure in failures:
            print("invalid forecast: %s" % failure, file=sys.stderr)
        return 1

    output_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(FORECAST + "\n")

    print(FORECAST)
    print(
        "wrote %s (%d words, %d characters)"
        % (path, len(FORECAST.split()), len(FORECAST))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
