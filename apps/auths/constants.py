"""Constants for the auths app."""

FIRST_NAME_MAX_LENGTH: int = 50
LAST_NAME_MAX_LENGTH: int = 50

EMAIL_REQUIRED_MESSAGE: str = "Email is required."
FIRST_NAME_REQUIRED_MESSAGE: str = "First name is required."
LAST_NAME_REQUIRED_MESSAGE: str = "Last name is required."
SUPERUSER_STAFF_MESSAGE: str = "Superuser must have is_staff=True."
SUPERUSER_SUPERUSER_MESSAGE: str = "Superuser must have is_superuser=True."

ACCESS_TOKEN_HEADER: str = "X-Access-Token"
REFRESH_TOKEN_HEADER: str = "X-Refresh-Token"

INVALID_CREDENTIALS_MESSAGE: str = "Invalid email or password."
EMAIL_TAKEN_MESSAGE: str = "A user with this email already exists."
