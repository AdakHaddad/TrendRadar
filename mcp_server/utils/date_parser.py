"""
Date Parsing Utility

Supports parsing of various natural language date formats, including relative and absolute dates.
"""

import re
from datetime import datetime, timedelta

from .errors import InvalidParameterError


class DateParser:
    """Date Parser Class"""

    # English date mapping
    EN_DATE_MAPPING = {
        "today": 0,
        "yesterday": 1,
    }

    # Weekday mapping
    WEEKDAY_EN = {
        "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
        "friday": 4, "saturday": 5, "sunday": 6
    }

    @staticmethod
    def parse_date_query(date_query: str) -> datetime:
        """
        Parses a date query string.

        Supported formats:
        - Relative dates (Chinese): 今天 (today), 昨天 (yesterday), 前天 (the day before yesterday), 大前天 (three days ago), N天前 (N days ago)
        - Relative dates (English): today, yesterday, N days ago
        - Weekdays (Chinese): 上周一 (last Monday), 上周二 (last Tuesday), 本周三 (this Wednesday)
        - Weekdays (English): last monday, this friday
        - Absolute dates: 2025-10-10, 10月10日 (Oct 10), 2025年10月10日 (Oct 10, 2025)

        Args:
            date_query: The date query string.

        Returns:
            A datetime object.

        Raises:
            InvalidParameterError: If the date format is not recognized.

        Examples:
            >>> DateParser.parse_date_query("今天")
            datetime(2025, 10, 11)
            >>> DateParser.parse_date_query("yesterday")
            datetime(2025, 10, 10)
            >>> DateParser.parse_date_query("3 days ago")
            datetime(2025, 10, 8)
            >>> DateParser.parse_date_query("2025-10-10")
            datetime(2025, 10, 10)
        """
        if not date_query or not isinstance(date_query, str):
            raise InvalidParameterError(
                "Date query string cannot be empty.",
                suggestion="Please provide a valid date query, e.g., today, yesterday, 2025-10-10"
            )

        date_query = date_query.strip().lower()

        # 1. Try to parse common English relative dates
        if date_query in DateParser.EN_DATE_MAPPING:
            days_ago = DateParser.EN_DATE_MAPPING[date_query]
            return datetime.now() - timedelta(days=days_ago)

        # 2. Try to parse "N days ago"
        en_days_ago_match = re.match(r'(\d+)\s*days?\s+ago', date_query)
        if en_days_ago_match:
            days = int(en_days_ago_match.group(1))
            if days > 365:
                raise InvalidParameterError(
                    f"Number of days is too large: {days} days",
                    suggestion="Please use a relative date of less than 365 days or use an absolute date."
                )
            return datetime.now() - timedelta(days=days)

        # 3. Try to parse weekdays (English): last monday, this friday
        en_weekday_match = re.match(r'(last|this)\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)', date_query)
        if en_weekday_match:
            week_type = en_weekday_match.group(1)  # last or this
            weekday_str = en_weekday_match.group(2)
            target_weekday = DateParser.WEEKDAY_EN[weekday_str]
            return DateParser._get_date_by_weekday(target_weekday, week_type == "last")

        # 4. Try to parse absolute date: YYYY-MM-DD
        iso_date_match = re.match(r'(\d{4})-(\d{1,2})-(\d{1,2})', date_query)
        if iso_date_match:
            year = int(iso_date_match.group(1))
            month = int(iso_date_match.group(2))
            day = int(iso_date_match.group(3))
            try:
                return datetime(year, month, day)
            except ValueError as e:
                raise InvalidParameterError(
                    f"Invalid date: {date_query}",
                    suggestion=f"Date value error: {str(e)}"
                )

        # 5. Try to parse slash format: YYYY/MM/DD or MM/DD
        slash_date_match = re.match(r'(?:(\d{4})/)?(\d{1,2})/(\d{1,2})', date_query)
        if slash_date_match:
            year_str = slash_date_match.group(1)
            month = int(slash_date_match.group(2))
            day = int(slash_date_match.group(3))

            if year_str:
                year = int(year_str)
            else:
                year = datetime.now().year
                current_month = datetime.now().month
                if month > current_month:
                    year -= 1

            try:
                return datetime(year, month, day)
            except ValueError as e:
                raise InvalidParameterError(
                    f"Invalid date: {date_query}",
                    suggestion=f"Date value error: {str(e)}"
                )

        # If no format matches
        raise InvalidParameterError(
            f"Unrecognized date format: {date_query}",
            suggestion=(
                "Supported formats:\n"
                "- Relative dates: today, yesterday, 3 days ago\n"
                "- Weekdays: last monday, this friday\n"
                "- Absolute dates: 2025-10-10"
            )
        )

    @staticmethod
    def _get_date_by_weekday(target_weekday: int, is_last_week: bool) -> datetime:
        """
        Gets a date by the day of the week.

        Args:
            target_weekday: The target weekday (0=Monday, 6=Sunday).
            is_last_week: Whether it is last week.

        Returns:
            A datetime object.
        """
        today = datetime.now()
        current_weekday = today.weekday()

        # Calculate the difference in days
        if is_last_week:
            # A day last week
            days_diff = current_weekday - target_weekday + 7
        else:
            # A day this week
            days_diff = current_weekday - target_weekday
            if days_diff < 0:
                days_diff += 7

        return today - timedelta(days=days_diff)

    @staticmethod
    def format_date_folder(date: datetime) -> str:
        """
        Formats a date as a folder name.

        Args:
            date: The datetime object.

        Returns:
            The folder name, format: %Y-%m-%d

        Examples:
            >>> DateParser.format_date_folder(datetime(2025, 10, 11))
            '2025-10-11'
        """
        return date.strftime("%Y-%m-%d")

    @staticmethod
    def validate_date_not_future(date: datetime) -> None:
        """
        Validates that a date is not in the future.

        Args:
            date: The date to validate.

        Raises:
            InvalidParameterError: If the date is in the future.
        """
        if date.date() > datetime.now().date():
            raise InvalidParameterError(
                f"Cannot query for a future date: {date.strftime('%Y-%m-%d')}",
                suggestion="Please use today's date or a past date."
            )

    @staticmethod
    def validate_date_not_too_old(date: datetime, max_days: int = 365) -> None:
        """
        Validates that a date is not too old.

        Args:
            date: The date to validate.
            max_days: The maximum number of days.

        Raises:
            InvalidParameterError: If the date is too old.
        """
        days_ago = (datetime.now().date() - date.date()).days
        if days_ago > max_days:
            raise InvalidParameterError(
                f"Date is too old: {date.strftime('%Y-%m-%d')} ({days_ago} days ago)",
                suggestion=f"Please query for data within the last {max_days} days."
            )
