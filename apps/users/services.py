from django.db import transaction
from .models import User

def top_up_balance(user: User, amount: float) -> User:
    with transaction.atomic():
        user.balance += amount
        user.save()
    return user
