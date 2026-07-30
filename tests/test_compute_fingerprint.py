from app.utils.fingerprint import compute_fingerprint


def test_cf():

    service_name = "payment-service"
    error_type = "NullPointerException"
    endpoint = "/api/v1/payments"

    result1 = compute_fingerprint(service_name, error_type, endpoint)
    result2 = compute_fingerprint(service_name, error_type, endpoint)

    assert result1 == result2


def test_cf_handle_none():
    result = compute_fingerprint(None, None, None)
    assert isinstance(result, str)
    assert len(result) == 16


def test_cf_handle_diff_values():

    result1 = compute_fingerprint(
        "payment-service", "NullPointerException", "/api/v1/payments"
    )
    result2 = compute_fingerprint("product-service", "TimeoutError", "/api/v1/product")

    assert result1 != result2


def test_compute_fingerprint_case_insensitive():
    result1 = compute_fingerprint("payment-service", "timeouterror", "/api/pay")
    result2 = compute_fingerprint("PAYMENT-SERVICE", "TIMEOUTERROR", "/API/PAY")

    assert result1 == result2


def test_cf_handle_empty_strings():
    result = compute_fingerprint("", "", "")
    assert isinstance(result, str)
    assert len(result) == 16


def test_cf_whitespace_sensitivity():
    result1 = compute_fingerprint("payment-service", "TimeoutError", "/api/pay")
    result2 = compute_fingerprint("payment-service ", "TimeoutError", "/api/pay")

    assert result1 != result2


def test_cf_argument_order_matters():
    result1 = compute_fingerprint("payment-service", "TimeoutError", "/api/pay")
    result2 = compute_fingerprint("TimeoutError", "payment-service", "/api/pay")
    assert result1 != result2


def test_cf_output_format():
    result = compute_fingerprint(
        "payment-service", "NullPointerException", "/api/v1/payments"
    )
    assert len(result) == 16
    assert all(c in "0123456789abcdef" for c in result)
