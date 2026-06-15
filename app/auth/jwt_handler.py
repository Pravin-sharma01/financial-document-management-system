from jose import jwt
from datetime import datetime,timedelta

SECRET_KEY = "mysecretkey"

ALGORITHM = "HS256"

def create_access_token(data):

    payload = data.copy()

    payload.update(
        {
            "exp":
            datetime.utcnow() +
            timedelta(hours=24)
        }
    )

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

#Update JWT Handler

from jose import jwt, JWTError

def verify_token(token):

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        return payload

    except JWTError:
        return None