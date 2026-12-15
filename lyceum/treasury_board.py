"""Treasury board — one next door, and a sentence for each door.

The order is the order already on the board. A door leaves the
"next" line only after it has been opened. Audit is in that list
and is not opened by this module.

Pseudocode
    next = the first door whose key is not in the used set
    the board line names that door and what it opens
    the used doors are named after it
"""
from __future__ import annotations

from typing import NamedTuple


class Door(NamedTuple):
    key: str
    name: str
    group: str
    opens: str


DOORS: tuple[Door, ...] = (
    Door("money_hub", "Money Hub", "BUILD",
         "Opens savings, the run rate, and this week's small purchases."),
    Door("pay_first", "Pay First", "BUILD",
         "Opens a paycheck with a part set aside before the rest is budgeted."),
    Door("save_more", "Save More", "BUILD",
         "Opens a raise and the part of it that goes to savings."),
    Door("compound", "Compound", "BUILD",
         "Opens a saved amount and a rate, grown forward."),
    Door("run_rate", "Run Rate", "BUILD",
         "Opens how many months the saved cash covers rent, utilities, food, and transportation."),
    Door("dream_bucket", "Dream Bucket", "BUILD",
         "Opens cash saved toward one named purchase."),
    Door("net_worth", "Net Worth", "INVEST",
         "Opens what you have, next to age times income divided by 10."),
    Door("allocate", "Allocate", "INVEST",
         "Opens an amount split across security, growth, and dream."),
    Door("all_seasons", "All Seasons", "INVEST",
         "Opens an amount split across the listed mix."),
    Door("critical_mass", "Critical Mass", "INVEST",
         "Opens when invested money covers a salary, and how long it lasts."),
    Door("core_four", "Core Four", "SPEND",
         "Opens rent, utilities, food, and transportation against the cash on hand."),
    Door("latte", "Latte", "SPEND",
         "Opens small purchases and their weekly total."),
    Door("wishlist", "Wishlist", "SPEND",
         "Opens a purchase held until its wait is over."),
    Door("time_cost", "Time Cost", "SPEND",
         "Opens a price shown as hours of work."),
    Door("audit", "Audit", "SPEND",
         "Opens the list of recurring charges."),
    Door("spending", "Spending", "SPEND",
         "Opens expenses next to rent, utilities, food, and transportation."),
    Door("fees", "Fees", "SPEND",
         "Opens a fund fee next to a lower fee."),
)

WHY_CAPTION = "your Why"


def set_aside_figure(amount: float) -> str:
    """The one money figure on the first Treasury view.

    ``amount`` is the stored set-aside: opening balance plus paycheck
    amounts already saved. This does not compute a new balance.
    """
    return f"Set aside: ${float(amount):,.2f}."


def next_door(used: set[str] | frozenset[str]) -> Door | None:
    for door in DOORS:
        if door.key not in used:
            return door
    return None


def board_line(used: set[str] | frozenset[str]) -> str:
    """One next door, then the doors already opened."""
    nxt = next_door(used)
    opened = [door.name for door in DOORS if door.key in used]
    if nxt is None:
        line = "Every door has been opened."
    else:
        line = f"Next: {nxt.name}. {nxt.opens}"
    if opened:
        line += " Already opened: " + ", ".join(opened) + "."
    return line
