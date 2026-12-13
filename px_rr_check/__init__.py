def survey(entries):
    """Accept a listing unless it contains a symlink."""
    for name, is_dir, is_symlink in entries:
        if is_symlink:
            return False
        if name == '.git' and is_dir:
            continue
    return True
