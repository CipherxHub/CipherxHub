"""One place to change app names and store links.
Set `name` when a new name is decided, and `live` to True once the Google Play page is public."""
APPS = {
    "fitkatori": dict(name="FitKatori", screen="FitKatori", package="com.fitkatori.app", live=False),
    "flipnook": dict(name="Flipnook", screen="Flipnook", package="com.cipherxhub.flipnook", live=False),
    "campus": dict(name=None, working="Campus app", screen="Attendance", package=None, live=False),
    "clackdeck": dict(name="Clackdeck", screen="Clackdeck", package="com.cipherxhub.clackdeck", live=False),
    "lapdeck": dict(name="Lapdeck", screen="Lapdeck", package="com.cipherxhub.lapdeck", live=False),
    "repairs": dict(name=None, working="Campus repairs app", screen="Repairs", package=None, live=False),
}


def title(key):
    a = APPS[key]
    return a["name"] or a["working"]


def screen(key):
    a = APPS[key]
    return a["name"] or a["screen"]


def store(key):
    return f"https://play.google.com/store/apps/details?id={APPS[key]['package']}"
