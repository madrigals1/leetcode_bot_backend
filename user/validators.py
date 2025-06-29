from django.core.validators import RegexValidator

USERNAME_VALIDATOR = RegexValidator(
    regex=r"^[a-zA-Z0-9_-]+$",
    message="Username can only contain letters, numbers, hyphens and underscores",
)
