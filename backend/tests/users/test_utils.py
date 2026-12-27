from movie_tracker.users import utils


def test_encode_base64():
    assert utils.encode_base64("test") == "dGVzdA"


def test_decode_base64():
    assert utils.decode_base64("dGVzdA") == "test"


def test_generate_username():
    assert len(utils.generate_username()) == 30
