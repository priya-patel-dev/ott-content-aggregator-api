from src.core.security import hash_password, verify_password


def test_password_is_hashed():
    password = "MyPassword123"

    hashed = hash_password(password)

    assert hashed != password


def test_correct_password_verification():
    password = "MyPassword123"

    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


def test_wrong_password_verification():
    password = "MyPassword123"

    hashed = hash_password(password)

    assert verify_password("WrongPassword123", hashed) is False


def test_same_password_generates_different_hashes():
    password = "MyPassword123"

    hash1 = hash_password(password)
    hash2 = hash_password(password)

    assert hash1 != hash2
    assert verify_password(password, hash1) is True
    assert verify_password(password, hash2) is True