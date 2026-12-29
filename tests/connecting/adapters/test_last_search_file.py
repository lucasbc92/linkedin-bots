"""The link of the last results page walked, kept for ``connect --resume``."""
from linkedin_bots.connecting.adapters.last_search_file import LastSearchFile

LINK = "https://www.linkedin.com/search/results/people/?title=%22tech%20recruiter%22&page=8"


def test_the_last_link_saved_is_the_one_loaded(isolated_data_home):
    LastSearchFile().save(LINK.replace("page=8", "page=7"))
    LastSearchFile().save(LINK)
    assert LastSearchFile().load() == LINK
    assert (isolated_data_home / "connecting" / "last_search.txt").is_file()


def test_nothing_saved_yet_loads_none():
    assert LastSearchFile().load() is None


def test_a_link_that_cannot_be_written_does_not_stop_the_run(tmp_path, caplog):
    LastSearchFile(tmp_path / "missing" / "last_search.txt").save(LINK)
    assert "Could not save" in caplog.text
