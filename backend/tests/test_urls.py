from app.services.news.urls import normalize_url, url_hash


def test_strips_tracking_params():
    url = "https://example.com/news/story?utm_source=twitter&utm_campaign=launch&id=7"
    assert normalize_url(url) == "https://example.com/news/story?id=7"


def test_tracking_params_matched_case_insensitively():
    assert normalize_url("https://e.com/p?UTM_Source=x&k=1") == "https://e.com/p?k=1"


def test_drops_fragment_and_lowercases_host():
    assert normalize_url("https://EXAMPLE.com/News/A#comments") == ("https://example.com/News/A")


def test_param_order_is_stable():
    assert normalize_url("https://e.com/p?b=2&a=1") == normalize_url("https://e.com/p?a=1&b=2")


def test_path_case_is_preserved():
    assert normalize_url("https://e.com/Article-Title") == "https://e.com/Article-Title"


def test_same_story_hashes_equal_regardless_of_tracking():
    tracked = "https://www.bbc.co.uk/news/world-12345?utm_medium=feed&fbclid=abc"
    clean = "https://www.bbc.co.uk/news/world-12345"
    assert url_hash(tracked) == url_hash(clean)


def test_different_urls_hash_differently():
    assert url_hash("https://e.com/1") != url_hash("https://e.com/2")


def test_hash_is_64_hex_chars():
    assert len(url_hash("https://e.com/1")) == 64
    int(url_hash("https://e.com/1"), 16)  # raises if not hex
