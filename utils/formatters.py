def format_time(ms: float) -> str:
    """Format milliseconds to HH:MM:SS.mmm"""
    seconds = ms / 1000.0
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms_frac = int((seconds - int(seconds)) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms_frac:03d}"

def parse_time(time_str: str) -> float:
    """Parse HH:MM:SS.mmm to milliseconds"""
    parts = time_str.replace(',', '.').split(':')
    if len(parts) == 3:
        h, m, s = parts
        return (int(h) * 3600 + int(m) * 60 + float(s)) * 1000
    return 0.0
