"""
Parameter Validation Utility

Provides unified parameter validation functions.
"""

from datetime import datetime
from typing import List, Optional
import os
import yaml

from .errors import InvalidParameterError
from .date_parser import DateParser


def get_supported_platforms() -> List[str]:
    """
    Dynamically gets the list of supported platforms from config.yaml.

    Returns:
        A list of platform IDs.

    Note:
        - Returns an empty list on failure, allowing all platforms to pass (fallback strategy).
        - The platform list comes from the `platforms` configuration in config/config.yaml.
    """
    try:
        # Get the path to config.yaml (relative to the current file)
        current_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(current_dir, "..", "..", "config", "config.yaml")
        config_path = os.path.normpath(config_path)

        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
            platforms = config.get('platforms', [])
            return [p['id'] for p in platforms if 'id' in p]
    except Exception as e:
        # Fallback: return an empty list, allowing all platforms
        print(f"Warning: Could not load platform configuration ({config_path}): {e}")
        return []


def validate_platforms(platforms: Optional[List[str]]) -> List[str]:
    """
    Validates a list of platforms.

    Args:
        platforms: A list of platform IDs, or None to use all platforms configured in config.yaml.

    Returns:
        A validated list of platforms.

    Raises:
        InvalidParameterError: If a platform is not supported.

    Note:
        - If platforms=None, returns the list of platforms configured in config.yaml.
        - Validates that the platform IDs are in the `platforms` configuration of config.yaml.
        - If the configuration fails to load, all platforms are allowed to pass (fallback strategy).
    """
    supported_platforms = get_supported_platforms()

    if platforms is None:
        # Return the list of platforms from the configuration file (user's default configuration)
        return supported_platforms if supported_platforms else []

    if not isinstance(platforms, list):
        raise InvalidParameterError("The `platforms` parameter must be a list.")

    if not platforms:
        # If the list is empty, return the list of platforms from the configuration file
        return supported_platforms if supported_platforms else []

    # If the configuration fails to load (supported_platforms is empty), allow all platforms to pass
    if not supported_platforms:
        print("Warning: Platform configuration not loaded, skipping platform validation.")
        return platforms

    # Validate that each platform is in the configuration
    invalid_platforms = [p for p in platforms if p not in supported_platforms]
    if invalid_platforms:
        raise InvalidParameterError(
            f"Unsupported platforms: {', '.join(invalid_platforms)}",
            suggestion=f"Supported platforms (from config.yaml): {', '.join(supported_platforms)}"
        )

    return platforms


def validate_limit(limit: Optional[int], default: int = 20, max_limit: int = 1000) -> int:
    """
    Validates the limit parameter.

    Args:
        limit: The limit number.
        default: The default value.
        max_limit: The maximum limit.

    Returns:
        The validated limit value.

    Raises:
        InvalidParameterError: If the parameter is invalid.
    """
    if limit is None:
        return default

    if not isinstance(limit, int):
        raise InvalidParameterError("The `limit` parameter must be an integer.")

    if limit <= 0:
        raise InvalidParameterError("`limit` must be greater than 0.")

    if limit > max_limit:
        raise InvalidParameterError(
            f"`limit` cannot exceed {max_limit}.",
            suggestion=f"Please use pagination or reduce the limit value."
        )

    return limit


def validate_date(date_str: str) -> datetime:
    """
    Validates the date format.

    Args:
        date_str: The date string (YYYY-MM-DD).

    Returns:
        A datetime object.

    Raises:
        InvalidParameterError: If the date format is incorrect.
    """
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        raise InvalidParameterError(
            f"Incorrect date format: {date_str}",
            suggestion="Please use the YYYY-MM-DD format, e.g., 2025-10-11"
        )


def validate_date_range(date_range: Optional[dict]) -> Optional[tuple]:
    """
    Validates a date range.

    Args:
        date_range: A date range dictionary {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}.

    Returns:
        A tuple of (start_date, end_date), or None.

    Raises:
        InvalidParameterError: If the date range is invalid.
    """
    if date_range is None:
        return None

    if not isinstance(date_range, dict):
        raise InvalidParameterError("`date_range` must be a dictionary.")

    start_str = date_range.get("start")
    end_str = date_range.get("end")

    if not start_str or not end_str:
        raise InvalidParameterError(
            "`date_range` must contain `start` and `end` fields.",
            suggestion='e.g., {"start": "2025-10-01", "end": "2025-10-11"}'
        )

    start_date = validate_date(start_str)
    end_date = validate_date(end_str)

    if start_date > end_date:
        raise InvalidParameterError(
            "The start date cannot be later than the end date.",
            suggestion=f"start: {start_str}, end: {end_str}"
        )

    # Check if the date is in the future
    today = datetime.now().date()
    if start_date.date() > today or end_date.date() > today:
        # Get available date range suggestion
        try:
            from ..services.data_service import DataService
            data_service = DataService()
            earliest, latest = data_service.get_available_date_range()

            if earliest and latest:
                available_range = f"{earliest.strftime('%Y-%m-%d')} to {latest.strftime('%Y-%m-%d')}"
            else:
                available_range = "No data available."
        except Exception:
            available_range = "Unknown (please check the output directory)."

        future_dates = []
        if start_date.date() > today:
            future_dates.append(start_str)
        if end_date.date() > today and end_str != start_str:
            future_dates.append(end_str)

        raise InvalidParameterError(
            f"Future dates are not allowed: {', '.join(future_dates)} (current date: {today.strftime('%Y-%m-%d')})",
            suggestion=f"Currently available data range: {available_range}"
        )

    return (start_date, end_date)


def validate_keyword(keyword: str) -> str:
    """
    Validates a keyword.

    Args:
        keyword: The search keyword.

    Returns:
        The processed keyword.

    Raises:
        InvalidParameterError: If the keyword is invalid.
    """
    if not keyword:
        raise InvalidParameterError("`keyword` cannot be empty.")

    if not isinstance(keyword, str):
        raise InvalidParameterError("`keyword` must be a string.")

    keyword = keyword.strip()

    if not keyword:
        raise InvalidParameterError("`keyword` cannot be whitespace.")

    if len(keyword) > 100:
        raise InvalidParameterError(
            "`keyword` cannot be longer than 100 characters.",
            suggestion="Please use a more concise keyword."
        )

    return keyword


def validate_top_n(top_n: Optional[int], default: int = 10) -> int:
    """
    Validates the top N parameter.

    Args:
        top_n: The top N number.
        default: The default value.

    Returns:
        The validated value.

    Raises:
        InvalidParameterError: If the parameter is invalid.
    """
    return validate_limit(top_n, default=default, max_limit=100)


def validate_mode(mode: Optional[str], valid_modes: List[str], default: str) -> str:
    """
    Validates the mode parameter.

    Args:
        mode: The mode string.
        valid_modes: A list of valid modes.
        default: The default mode.

    Returns:
        The validated mode.

    Raises:
        InvalidParameterError: If the mode is invalid.
    """
    if mode is None:
        return default

    if not isinstance(mode, str):
        raise InvalidParameterError("`mode` must be a string.")

    if mode not in valid_modes:
        raise InvalidParameterError(
            f"Invalid mode: {mode}",
            suggestion=f"Supported modes: {', '.join(valid_modes)}"
        )

    return mode


def validate_config_section(section: Optional[str]) -> str:
    """
    Validates the configuration section parameter.

    Args:
        section: The name of the configuration section.

    Returns:
        The validated configuration section.

    Raises:
        InvalidParameterError: If the configuration section is invalid.
    """
    valid_sections = ["all", "crawler", "push", "keywords", "weights"]
    return validate_mode(section, valid_sections, "all")


def validate_date_query(
    date_query: str,
    allow_future: bool = False,
    max_days_ago: int = 365
) -> datetime:
    """
    Validates and parses a date query string.

    Args:
        date_query: The date query string.
        allow_future: Whether to allow future dates.
        max_days_ago: The maximum number of days ago that can be queried.

    Returns:
        The parsed datetime object.

    Raises:
        InvalidParameterError: If the date query is invalid.

    Examples:
        >>> validate_date_query("yesterday")
        datetime(2025, 10, 10)
        >>> validate_date_query("2025-10-10")
        datetime(2025, 10, 10)
    """
    if not date_query:
        raise InvalidParameterError(
            "Date query string cannot be empty.",
            suggestion="Please provide a date query, e.g., today, yesterday, 2025-10-10"
        )

    # Parse the date using DateParser
    parsed_date = DateParser.parse_date_query(date_query)

    # Validate that the date is not in the future
    if not allow_future:
        DateParser.validate_date_not_future(parsed_date)

    # Validate that the date is not too old
    DateParser.validate_date_not_too_old(parsed_date, max_days=max_days_ago)

    return parsed_date

