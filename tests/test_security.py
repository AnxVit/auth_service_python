import pytest
from jose import jwt
from unittest.mock import patch

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_token,
)
from app.core.config import settings

def test_hash_and_verify_password():
    password = "mysecret123"

    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("wrongpassword", hashed) is False

@patch("app.core.security._now", return_value=1000)
@patch("jose.jwt.timegm")
def test_create_access_token(mock_timegm, mock_time):
    mock_timegm.return_value = 1000
    token = create_access_token("123", "admin")

    decoded = jwt.decode(
        token,
        settings.JWT_SECRET,
        algorithms=[settings.JWT_ALG],
    )

    assert decoded["sub"] == "123"
    assert decoded["role"] == "admin"
    assert decoded["iat"] == 1000
    assert decoded["exp"] == 1000 + settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60

@patch("app.core.security._now", return_value=1000)
@patch("jose.jwt.timegm")
def test_decode_token(mock_timegm, mock_time):
    mock_timegm.return_value = 1000
    token = create_access_token("42", "user")

    payload = decode_token(token)

    assert payload["sub"] == "42"
    assert payload["role"] == "user"

def test_decode_invalid_token():
    with pytest.raises(jwt.JWTError):
        decode_token("invalid_token")