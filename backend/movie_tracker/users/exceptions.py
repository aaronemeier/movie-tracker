from movie_tracker.core.exceptions import ClientException


class CannotCreateUser(ClientException):
    default_detail = "Cannot create user with provided data"
    default_code = "cannot_create_user"


class EmailAlreadyUsed(ClientException):
    default_detail = "Email is already used"
    default_code = "email_already_used"


class PasswordRequirementNotMet(ClientException):
    default_detail = (
        # - UserAttributeSimilarityValidator: Must not contain users email or username
        # - CommonPasswordValidator: Must not be on the list of common passwords (https://gist.github.com/roycewilliams/226886fd01572964e1431ac8afc999ce)
        # - MinimumLengthValidator: Must be at least 8 characters long
        # - NumericPasswordValidator: Must be numeric
        "Password must be at least 8 characters long, "
        "must not be on the list of common passwords, "
        "must not be entirely numeric, "
        "and must not contain your email or username."
    )
    default_code = "password_requirement_not_met"


class InvalidToken(ClientException):
    default_detail = "Invalid token for given user."
    default_code = "invalid_token"


class InvalidUserId(ClientException):
    default_detail = "Invalid user id or user doesn't exist."
    default_code = "invalid_uid"


class InvalidPassword(ClientException):
    default_detail = "Invalid password."
    default_code = "invalid_password"
