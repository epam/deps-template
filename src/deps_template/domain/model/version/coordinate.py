from deps_template.domain.guards import Guard, ImmutableCheck, RangeCheck

__all__ = ["Coordinate"]


class Coordinate:
    x = Guard[float](float, ImmutableCheck(), RangeCheck(min_value=0, max_value=1))
    y = Guard[float](float, ImmutableCheck(), RangeCheck(min_value=0, max_value=1))
    w = Guard[float](float, ImmutableCheck(), RangeCheck(min_value=0, max_value=1))
    h = Guard[float](float, ImmutableCheck(), RangeCheck(min_value=0, max_value=1))

    def __init__(self, x: float, y: float, w: float, h: float) -> None:
        self.x = x
        self.y = y
        self.w = w
        self.h = h

        self.validate()

    def __eq__(self, other: object) -> bool:
        return isinstance(other, self.__class__) and (  # noqa: WPS222
            round(self.x, 6) == round(other.x, 6)
            and round(self.y, 6) == round(other.y, 6)
            and round(self.w, 6) == round(other.w, 6)
            and round(self.h, 6) == round(other.h, 6)
        )

    @property
    def y_max(self) -> float:
        return self.y + self.h

    @property
    def x_max(self) -> float:
        return self.x + self.w

    @property
    def y_center(self) -> float:
        return self.y + self.h / 2.0  # noqa: WPS432

    @property
    def x_center(self) -> float:
        return self.x + self.w / 2.0  # noqa: WPS432

    def validate(self) -> None:
        if self.y_max > 1.0 and round(self.y_max, 6) != 1.0:  # noqa: WPS459
            raise ValueError(f"Sum of y and h is more than 1.0 ({self.y_max})")

        if self.x_max > 1.0 and round(self.x_max, 6) != 1.0:  # noqa: WPS459
            raise ValueError(f"Sum of x and w is more than 1.0 ({self.x_max})")
