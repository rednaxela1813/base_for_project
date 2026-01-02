# users/signals.py

from django.dispatch import Signal

# sender = CustomUser
user_created = Signal()           # kwargs: user
user_activated = Signal()         # kwargs: user
user_deactivated = Signal()       # kwargs: user
user_password_changed = Signal()  # kwargs: user
