"""
Handler registration.

pyTelegramBotAPI dispatches an update to the FIRST registered handler whose
filter matches, so import order is behaviour: `fallback` holds a catch-all and
must stay last.
"""
from . import menu          # noqa: F401
from . import sovereignty   # noqa: F401
from . import bitcoin       # noqa: F401
from . import youtube       # noqa: F401
from . import fallback      # noqa: F401  (catch-all: must be imported last)
