import locale
from pathlib import Path

import pytest

from parcel_desk import ParcelDeskError
from parcel_desk.db import open_database
from parcel_desk.receipts import render_receipt

# Each groups thousands its own way, unlike the C locale.
OTHER_LOCALES = ["de_DE.UTF-8", "fr_FR.UTF-8", "en_US.UTF-8"]


def test_the_receipt_shows_the_order_on_its_locations_clock(shop: Path) -> None:
    with open_database(shop) as connection:
        receipt = render_receipt(connection, "ord-1003")

    assert receipt == (
        "Parcel Desk collection receipt\n"
        "Order: ord-1003\n"
        "Location: Harbour Street (Europe/London)\n"
        "Placed: 2026-03-28T09:00:00+00:00\n"
        "Ready: 2026-03-29T02:30:00+01:00\n"
        "Collected: 2026-03-29T10:15:00+01:00\n"
    )


def test_an_order_not_collected_has_no_receipt(shop: Path) -> None:
    with open_database(shop) as connection:
        with pytest.raises(ParcelDeskError, match="has not been collected"):
            render_receipt(connection, "ord-1002")


def render_under(name: str, shop: Path) -> tuple[str, str]:
    """The receipt, and a number formatted by the locale, under locale ``name``."""
    saved = locale.setlocale(locale.LC_ALL)
    locale.setlocale(locale.LC_ALL, name)
    try:
        with open_database(shop) as connection:
            receipt = render_receipt(connection, "ord-2001")
        return receipt, locale.format_string("%d", 1234567, grouping=True)
    finally:
        locale.setlocale(locale.LC_ALL, saved)


def test_the_receipt_is_the_same_under_two_locales(shop: Path) -> None:
    def available(name: str) -> bool:
        saved = locale.setlocale(locale.LC_ALL)
        try:
            locale.setlocale(locale.LC_ALL, name)
        except locale.Error:
            return False
        finally:
            locale.setlocale(locale.LC_ALL, saved)
        return True

    other = next((name for name in OTHER_LOCALES if available(name)), None)
    assert other, f"none of {OTHER_LOCALES} is installed, so nothing was compared"

    receipt_c, number_c = render_under("C", shop)
    receipt_other, number_other = render_under(other, shop)

    assert number_c != number_other, "the two locales format numbers alike"
    assert receipt_c == receipt_other
    assert "Orchard Lane Café" in receipt_c
