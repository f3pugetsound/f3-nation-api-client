"""Immutable domain models returned by the F3 Nation API."""

from dataclasses import dataclass
from datetime import date
from typing import Any

from .errors import F3NationResponseError


def _mapping(value: object, field: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise F3NationResponseError(f"{field} must be an object")
    return value


def _integer(data: dict[str, Any], key: str, field: str) -> int:
    value = data.get(key)
    if not isinstance(value, int) or isinstance(value, bool):
        raise F3NationResponseError(f"{field} must be an integer")
    return value


def _boolean(data: dict[str, Any], key: str, field: str) -> bool:
    value = data.get(key)
    if not isinstance(value, bool):
        raise F3NationResponseError(f"{field} must be a boolean")
    return value


def _optional_string(data: dict[str, Any], key: str, field: str) -> str | None:
    value = data.get(key)
    if value is not None and not isinstance(value, str):
        raise F3NationResponseError(f"{field} must be a string or null")
    return value


def _optional_integer(data: dict[str, Any], key: str, field: str) -> int | None:
    value = data.get(key)
    if value is not None and (not isinstance(value, int) or isinstance(value, bool)):
        raise F3NationResponseError(f"{field} must be an integer or null")
    return value


def _optional_number(data: dict[str, Any], key: str, field: str) -> float | None:
    value = data.get(key)
    if value is None:
        return None
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise F3NationResponseError(f"{field} must be a number or null")
    return float(value)


@dataclass(frozen=True, slots=True)
class AO:
    id: int
    name: str | None
    region_id: int
    region_name: str | None = None

    @classmethod
    def from_dict(cls, value: object) -> "AO":
        data = _mapping(value, "AO")
        return cls(
            id=_integer(data, "id", "AO.id"),
            name=_optional_string(data, "name", "AO.name"),
            region_id=_integer(data, "regionId", "AO.regionId"),
            region_name=_optional_string(data, "regionName", "AO.regionName"),
        )


@dataclass(frozen=True, slots=True)
class RegionAO:
    id: int
    region_id: int
    name: str | None
    is_active: bool
    slack_channel_id: str | None

    @classmethod
    def from_dict(cls, value: object) -> "RegionAO":
        data = _mapping(value, "RegionAO")
        raw_meta = data.get("meta")
        meta = {} if raw_meta is None else _mapping(raw_meta, "RegionAO.meta")
        return cls(
            id=_integer(data, "id", "RegionAO.id"),
            region_id=_integer(data, "parentId", "RegionAO.parentId"),
            name=_optional_string(data, "name", "RegionAO.name"),
            is_active=_boolean(data, "isActive", "RegionAO.isActive"),
            slack_channel_id=_optional_string(
                meta, "slack_channel_id", "RegionAO.meta.slack_channel_id"
            ),
        )


@dataclass(frozen=True, slots=True)
class Location:
    id: int
    name: str
    region_id: int | None
    is_active: bool

    @classmethod
    def from_dict(cls, value: object) -> "Location":
        data = _mapping(value, "Location")
        name = data.get("locationName")
        if not isinstance(name, str):
            raise F3NationResponseError("Location.locationName must be a string")
        return cls(
            id=_integer(data, "id", "Location.id"),
            name=name,
            region_id=_optional_integer(data, "regionId", "Location.regionId"),
            is_active=_boolean(data, "isActive", "Location.isActive"),
        )


@dataclass(frozen=True, slots=True)
class EventInstance:
    id: int
    name: str | None
    org_id: int
    start_date: date
    is_active: bool
    ao_name: str | None = None
    pax_count: int | None = None
    fng_count: int | None = None
    location_name: str | None = None
    backblast_ts: float | None = None
    location_id: int | None = None

    @classmethod
    def from_dict(cls, value: object) -> "EventInstance":
        data = _mapping(value, "EventInstance")
        raw_date = data.get("startDate")
        if not isinstance(raw_date, str):
            raise F3NationResponseError("EventInstance.startDate must be a string")
        try:
            start_date = date.fromisoformat(raw_date)
        except ValueError as error:
            raise F3NationResponseError("EventInstance.startDate must be an ISO date") from error
        return cls(
            id=_integer(data, "id", "EventInstance.id"),
            name=_optional_string(data, "name", "EventInstance.name"),
            org_id=_integer(data, "orgId", "EventInstance.orgId"),
            start_date=start_date,
            is_active=_boolean(data, "isActive", "EventInstance.isActive"),
            ao_name=_optional_string(data, "aoName", "EventInstance.aoName"),
            pax_count=_optional_integer(data, "paxCount", "EventInstance.paxCount"),
            fng_count=_optional_integer(data, "fngCount", "EventInstance.fngCount"),
            location_id=_optional_integer(data, "locationId", "EventInstance.locationId"),
            location_name=_optional_string(data, "locationName", "EventInstance.locationName"),
            backblast_ts=_optional_number(data, "backblastTs", "EventInstance.backblastTs"),
        )


@dataclass(frozen=True, slots=True)
class AttendanceUser:
    id: int
    f3_name: str | None

    @classmethod
    def from_dict(cls, value: object) -> "AttendanceUser":
        data = _mapping(value, "AttendanceUser")
        return cls(
            id=_integer(data, "id", "AttendanceUser.id"),
            f3_name=_optional_string(data, "f3Name", "AttendanceUser.f3Name"),
        )


@dataclass(frozen=True, slots=True)
class AttendanceType:
    id: int
    name: str

    @classmethod
    def from_dict(cls, value: object) -> "AttendanceType":
        data = _mapping(value, "AttendanceType")
        name = data.get("type")
        if not isinstance(name, str):
            raise F3NationResponseError("AttendanceType.type must be a string")
        return cls(id=_integer(data, "id", "AttendanceType.id"), name=name)


@dataclass(frozen=True, slots=True)
class AttendanceRecord:
    id: int
    user_id: int
    event_instance_id: int
    is_planned: bool
    user: AttendanceUser | None
    types: tuple[AttendanceType, ...]

    @classmethod
    def from_dict(cls, value: object) -> "AttendanceRecord":
        data = _mapping(value, "AttendanceRecord")
        raw_types = data.get("attendanceTypes")
        if not isinstance(raw_types, list):
            raise F3NationResponseError("AttendanceRecord.attendanceTypes must be an array")
        raw_user = data.get("user")
        return cls(
            id=_integer(data, "id", "AttendanceRecord.id"),
            user_id=_integer(data, "userId", "AttendanceRecord.userId"),
            event_instance_id=_integer(data, "eventInstanceId", "AttendanceRecord.eventInstanceId"),
            is_planned=_boolean(data, "isPlanned", "AttendanceRecord.isPlanned"),
            user=None if raw_user is None else AttendanceUser.from_dict(raw_user),
            types=tuple(AttendanceType.from_dict(item) for item in raw_types),
        )
