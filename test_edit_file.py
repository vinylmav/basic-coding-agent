import pytest
from edit_file import edit_file

# case 1: file = not found, old_str = empty:
# should create a new file.
def test_invalid_file_and_string_not_given(tmp_path):
    f = tmp_path / "non_existent.py"
    text = "abc"
    result = edit_file(str(f), "", text)
    assert result == f"File created successfully with given new_str at {str(f)}"
    assert f.read_text() == text

# case 2: file = not found, old_str = not empty
# should raise file not found error to replace the given text
def test_file_not_found(tmp_path):
    f = tmp_path / "non_existent.py"
    with pytest.raises(FileNotFoundError):
        edit_file(str(f), "abc", "xyz")

# case 3: file = found, old_str = empty
# this corrupts the file, inserting the given new_str between evert character
def test_corrupting_file_with_old_str(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("something")
    with pytest.raises(ValueError):
        edit_file(str(f), "", "abc")
    assert f.read_text() == "something"

# case 4: file = found, old_str = not empty, occurences = 0
# should say old_str not found in file
def test_zero_occurences_old_str(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("abcdef")
    with pytest.raises(ValueError):
        edit_file(str(f), "xyz", "jkl")
    assert f.read_text() == "abcdef"

# case 5: file = found, old_str = not empty, occurences = 1
# successfull replace of old_str with new_str
def test_successfull_file_edit(tmp_path):
    f = tmp_path / "success.txt"
    f.write_text("hey there!")
    result = edit_file(str(f), "hey", "hello")
    # assert result == "Successfully replaced old_str: 'hey' with new_str: 'hello'"
    # if the text is large, then that will get loaded in the context window. sharp observation. #noqa
    # this is the small result rule
    assert result == f"Replaced 1 occurence of old_str in {str(f)}"
    assert f.read_text() == "hello there!"

# case 6: file = found, old_str = not empty, occurences = > 1
# warn that more occurences are found, and to include more surrounding lines.
def test_include_more_old_str(tmp_path):
    f = tmp_path / "extra_occurences.txt"
    f.write_text("a a")
    with pytest.raises(ValueError):
        edit_file(str(f), "a", "b")
    assert f.read_text() == "a a"

# case 7: when a parent folder exists and we have a non-empty old_str
def test_parent_folder_with_non_empty_string(tmp_path):
    f = tmp_path / "utils" / "new.txt"
    assert edit_file(str(f), "", "hey") == f"File created successfully with given new_str at {str(f)}" #noqa
    assert f.read_text() == "hey"

# case 8: check empty folders don't pile up when we are give it a folder path
def test_failed_edit_creates_no_folders(tmp_path):
    f = tmp_path / "utils" / "dont_create.py"
    with pytest.raises(FileNotFoundError):
        edit_file(str(f), "abc", "def")
    assert not (tmp_path / "utils").exists()
