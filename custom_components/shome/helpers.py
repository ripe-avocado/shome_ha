"""Shared setup helpers for sHome platforms."""
from __future__ import annotations

from .coordinator import ShomeCoordinator


def inventory_by_id(coordinator: ShomeCoordinator) -> dict[str, dict]:
    """Map inventory id (e.g. 'jm01') -> {name, location, model}."""
    out: dict[str, dict] = {}
    for item in coordinator.data.get("inventory", []):
        if isinstance(item, dict) and item.get("id"):
            out[str(item["id"])] = item
    return out


def device_name(inv: dict[str, dict], prefix: str, address: str, fallback: str) -> str:
    """Friendly name from inventory (location/name), keyed by <prefix><address>."""
    item = inv.get(f"{prefix}{address}", {})
    return (
        item.get("name")
        or item.get("location")
        or fallback
    )


def track_devices(entry, coordinator: ShomeCoordinator, async_add_entities,
                  dtypes, make) -> None:
    """설정 시 있는 기기로 엔티티를 만들고, 이후 폴링에서 처음 보이는 기기도 추가한다 (#3).

    첫 조회에서 일부 타입이 빠져도(서버가 빈 목록 응답) 재스캔에서 보이면 그때 생긴다.
    make(dtype, address, inv) -> Entity
    """
    known: set[tuple[str, str]] = set()

    def _check() -> None:
        inv = inventory_by_id(coordinator)
        devices = coordinator.data.get("devices", {})
        new = []
        for dtype in dtypes:
            for addr in devices.get(dtype, {}):
                if (dtype, addr) not in known:
                    known.add((dtype, addr))
                    new.append(make(dtype, addr, inv))
        if new:
            async_add_entities(new)

    _check()
    entry.async_on_unload(coordinator.async_add_listener(_check))
