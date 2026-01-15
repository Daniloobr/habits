import random
from django import template

register = template.Library()

@register.filter(name='random_int')
def random_int(value, args):
    """
    Uso no template:
    {{ algo|random_int:"0,4" }}
    """
    try:
        min_val, max_val = map(int, args.split(','))
        return random.randint(min_val, max_val)
    except Exception:
        return 0
s