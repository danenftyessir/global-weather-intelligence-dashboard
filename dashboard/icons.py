def _svg(paths: str, size: int = 14) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round" '
        f'style="vertical-align:-2px;display:inline-block;margin-right:4px;">'
        f"{paths}</svg>"
    )


ICON_THERMOMETER = _svg(
    '<path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"/>'
)

ICON_DROPLET = _svg(
    '<path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/>'
)

ICON_CLOUD = _svg(
    '<path d="M18 10h-1.26A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z"/>'
)

ICON_CLOUD_RAIN = _svg(
    '<line x1="16" y1="13" x2="16" y2="21"/>'
    '<line x1="8" y1="13" x2="8" y2="21"/>'
    '<line x1="12" y1="15" x2="12" y2="23"/>'
    '<path d="M20 16.58A5 5 0 0 0 18 7h-1.26A8 8 0 1 0 4 15.25"/>'
)

ICON_WIND = _svg(
    '<path d="M9.59 4.59A2 2 0 1 1 11 8H2m10.59 11.41A2 2 0 1 0 14 16H2m15.73-8.27A2.5 2.5 0 1 1 19.5 12H2"/>'
)

ICON_SUN = _svg(
    '<circle cx="12" cy="12" r="5"/>'
    '<line x1="12" y1="1" x2="12" y2="3"/>'
    '<line x1="12" y1="21" x2="12" y2="23"/>'
    '<line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/>'
    '<line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/>'
    '<line x1="1" y1="12" x2="3" y2="12"/>'
    '<line x1="21" y1="12" x2="23" y2="12"/>'
    '<line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/>'
    '<line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/>'
)

ICON_FLAME = _svg(
    '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 '
    '.5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>'
)

ICON_SNOWFLAKE = _svg(
    '<line x1="12" y1="2" x2="12" y2="22"/>'
    '<path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>'
)

ICON_FACTORY = _svg(
    '<path d="M2 20a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V8l-7 5V8l-7 5V4a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/>'
    '<path d="M17 18h1"/><path d="M12 18h1"/><path d="M7 18h1"/>'
)

ICON_ALERT_TRIANGLE = _svg(
    '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>'
    '<line x1="12" y1="9" x2="12" y2="13"/>'
    '<line x1="12" y1="17" x2="12.01" y2="17"/>'
)

ICON_DATABASE = _svg(
    '<ellipse cx="12" cy="5" rx="9" ry="3"/>'
    '<path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/>'
    '<path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/>'
)

ICON_BAR_CHART = _svg(
    '<line x1="12" y1="20" x2="12" y2="10"/>'
    '<line x1="18" y1="20" x2="18" y2="4"/>'
    '<line x1="6" y1="20" x2="6" y2="16"/>'
)

ICON_MAP_PIN = _svg(
    '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/>'
    '<circle cx="12" cy="10" r="3"/>'
)

ICON_GLOBE = _svg(
    '<circle cx="12" cy="12" r="10"/>'
    '<line x1="2" y1="12" x2="22" y2="12"/>'
    '<path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>'
)

ICON_SMILE = _svg(
    '<circle cx="12" cy="12" r="10"/>'
    '<path d="M8 13s1.5 2 4 2 4-2 4-2"/>'
    '<line x1="9" y1="9" x2="9.01" y2="9"/>'
    '<line x1="15" y1="9" x2="15.01" y2="9"/>'
)

ICON_ACTIVITY = _svg(
    '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>'
)
