import unittest
from aurix.memory import MemoryValidationError
from aurix.memory.validation import (
    validate_key, validate_value, validate_kind, validate_limit, validate_revision,
)

class TestMemoryValidation(unittest.TestCase):
    def test_key_normalization(self):
        self.assertEqual(validate_key("  Preferred Language  "), "preferred language")

    def test_key_maximum(self):
        self.assertEqual(validate_key("a" * 80), "a" * 80)

    def test_value_preserves_case(self):
        self.assertEqual(validate_value("  PyThOn  "), "PyThOn")

    def test_unicode_value(self):
        self.assertEqual(validate_value("मुझे Python पसंद है"), "मुझे Python पसंद है")

    def test_value_maximum(self):
        self.assertEqual(validate_value("x" * 1000), "x" * 1000)

    def test_valid_kinds(self):
        for kind in ("fact", "preference"):
            self.assertEqual(validate_kind(kind), kind)

    def test_valid_limits(self):
        for n in (1, 50, 100):
            self.assertEqual(validate_limit(n), n)

    def test_valid_revisions(self):
        for n in (1, 2, 2**63 - 2):
            self.assertEqual(validate_revision(n), n)

    def test_reject_bad_keys(self):
        for value in (None, True, 123, "", " ", "a"*81, "a\n", "a\x00b",
                      "a\u200bb", "a/b", "a..b", "a;drop", "123", "a-", "नाम"):
            with self.subTest(value=value), self.assertRaises(MemoryValidationError):
                validate_key(value)

    def test_reject_bad_values(self):
        for value in (None, True, 1, "", " ", "x"*1001, "hi\nbye", "x\x00",
                      "\tPython", "x\u202e", "x\ud800"):
            with self.subTest(value=value), self.assertRaises(MemoryValidationError):
                validate_value(value)

    def test_sensitive_keys(self):
        for key in ("password", "db_password", "api-key", "accessToken",
                    "OTP", "private.key", "bank_account", "aadhaar", "pin",
                    "recovery code", "credit_card_number", "secret"):
            with self.subTest(key=key), self.assertRaises(MemoryValidationError):
                validate_key(key)

    def test_sensitive_values(self):
        for value in ("My password is something", "OTP: 123456",
                      "-----BEGIN RSA PRIVATE KEY-----", "Bearer abcdef",
                      "ghp_abcdefghijklmnop", "sk-abcdefghijklmnop",
                      "1234 5678 9012 3456", "my API key is value",
                      "AKIAABCDEFGHIJKLMNOP"):
            with self.subTest(value=value), self.assertRaises(MemoryValidationError):
                validate_value(value)

    def test_invalid_kinds(self):
        for value in ("", "FACT", "episodic", True, None, []):
            with self.subTest(value=value), self.assertRaises(MemoryValidationError):
                validate_kind(value)

    def test_invalid_limits(self):
        for value in (0, -1, 101, True, False, None, "5", 1.0, 10**100):
            with self.subTest(value=value), self.assertRaises(MemoryValidationError):
                validate_limit(value)

    def test_invalid_revisions(self):
        for value in (0, -1, True, None, "1", 1.0, 2**63-1, 10**100):
            with self.subTest(value=value), self.assertRaises(MemoryValidationError):
                validate_revision(value)
