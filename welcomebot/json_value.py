"""One decoded JSON value from MQTT or HTTP."""

type JsonValue = (
    bool | int | float | str | None | list["JsonValue"] | dict[str, "JsonValue"]
)
