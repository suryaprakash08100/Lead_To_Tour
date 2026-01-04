from settings import get_settings


settings = get_settings()


class CalendarRules:
    """
    Centralized business rules for calendar scheduling.

    These rules can later become:
    - Tenant-specific
    - Location-specific
    - Configurable from admin UI
    """

    @staticmethod
    def working_hours() -> dict:
        """
        Gym working hours (24h format).

        Example:
        9 AM to 9 PM
        """
        return {
            "start": 9,
            "end": 21,
        }

    @staticmethod
    def tour_duration_minutes() -> int:
        """
        Duration of one gym tour.
        """
        return settings.tour_duration_minutes

    @staticmethod
    def buffer_minutes() -> int:
        """
        Buffer time before and after each tour.
        """
        return settings.calendar_buffer_minutes

    @staticmethod
    def allow_weekends() -> bool:
        """
        Whether tours are allowed on weekends.
        """
        return True

    @staticmethod
    def max_tours_per_day() -> int:
        """
        Safety limit to avoid staff overload.
        """
        return 20
