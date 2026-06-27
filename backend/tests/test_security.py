"""Tests for core security module (JWT tokens, password hashing)."""

from datetime import timedelta

from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    create_token_pair,
    decode_token,
    verify_token,
    TokenPair,
)


class TestPasswordHashing:
    def test_hash_and_verify(self):
        password = "securepassword123"
        hashed = get_password_hash(password)
        assert hashed != password
        assert verify_password(password, hashed)

    def test_wrong_password(self):
        hashed = get_password_hash("correct")
        assert not verify_password("wrong", hashed)

    def test_different_hashes(self):
        h1 = get_password_hash("same")
        h2 = get_password_hash("same")
        assert h1 != h2  # bcrypt uses random salt


class TestAccessToken:
    def test_create_and_decode(self):
        data = {"sub": "user-123", "email": "a@b.com"}
        token = create_access_token(data)
        decoded = decode_token(token)
        assert decoded is not None
        assert decoded.user_id == "user-123"
        assert decoded.email == "a@b.com"

    def test_custom_expiry(self):
        data = {"sub": "user-1"}
        token = create_access_token(data, expires_delta=timedelta(minutes=5))
        decoded = decode_token(token)
        assert decoded is not None
        assert decoded.user_id == "user-1"


class TestRefreshToken:
    def test_create_and_decode(self):
        data = {"sub": "user-456", "email": "x@y.com"}
        token = create_refresh_token(data)
        decoded = decode_token(token)
        assert decoded is not None
        assert decoded.user_id == "user-456"

    def test_custom_expiry(self):
        data = {"sub": "user-2"}
        token = create_refresh_token(data, expires_delta=timedelta(days=1))
        decoded = decode_token(token)
        assert decoded is not None


class TestTokenPairCreation:
    def test_creates_both_tokens(self):
        pair = create_token_pair("user-789", "test@example.com")
        assert isinstance(pair, TokenPair)
        assert pair.token_type == "bearer"
        assert pair.access_token
        assert pair.refresh_token
        assert pair.access_token != pair.refresh_token

    def test_tokens_decode_correctly(self):
        pair = create_token_pair("uid", "e@mail.com")
        access_data = decode_token(pair.access_token)
        refresh_data = decode_token(pair.refresh_token)
        assert access_data is not None
        assert access_data.user_id == "uid"
        assert refresh_data is not None
        assert refresh_data.user_id == "uid"


class TestDecodeToken:
    def test_invalid_token(self):
        assert decode_token("not.a.token") is None

    def test_missing_sub(self):
        token = create_access_token({"email": "x@y.com"})
        decoded = decode_token(token)
        assert decoded is None


class TestVerifyToken:
    def test_access_token_type(self):
        token = create_access_token({"sub": "u1", "email": "a@b.com"})
        result = verify_token(token, token_type="access")
        assert result is not None
        assert result.user_id == "u1"

    def test_refresh_token_type(self):
        token = create_refresh_token({"sub": "u2", "email": "a@b.com"})
        result = verify_token(token, token_type="refresh")
        assert result is not None
        assert result.user_id == "u2"

    def test_wrong_token_type(self):
        token = create_access_token({"sub": "u3", "email": "a@b.com"})
        assert verify_token(token, token_type="refresh") is None

    def test_invalid_token(self):
        assert verify_token("garbage", token_type="access") is None
