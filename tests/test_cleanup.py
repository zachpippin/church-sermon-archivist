from copy import deepcopy

from church_sermon_archivist.cleanup import cleanup_transcript
from church_sermon_archivist.config import DEFAULT_CONFIG, DEFAULT_PROFILE


def test_cleanup_applies_glossary_and_paragraphs():
    config = deepcopy(DEFAULT_CONFIG)
    profile = deepcopy(DEFAULT_PROFILE)
    profile["church_name"] = "Example Church"
    profile["glossary"] = ["Example Church", "Jane Smith"]
    raw = "welcome to example church. my name is jane smith. open your bibles to john. this is a test. now we continue. amen."

    result = cleanup_transcript(raw, config, profile)

    assert "Example Church" in result.text
    assert "Jane Smith" in result.text
    assert "John" in result.text
    assert result.notes
