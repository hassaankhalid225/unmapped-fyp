from datetime import date

from app.modules.trips.service import opening_window


def test_opening_window_defaults_to_always_open():
    assert opening_window(None, date(2027, 6, 14)) == (0, 1440)


def test_opening_window_closed_day_and_ranges():
    hours = {"mon": [], "tue": [["09:00", "12:00"], ["14:00", "17:30"]]}
    assert opening_window(hours, date(2027, 6, 14)) == (0, 0)  # Monday
    assert opening_window(hours, date(2027, 6, 15)) == (540, 1050)  # Tuesday
    assert opening_window(hours, date(2027, 6, 16)) == (0, 1440)  # missing day = open
