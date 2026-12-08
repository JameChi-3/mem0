from mem0.utils.file_utils import file_read, file_write, file_write_msg


def test_file_write_and_read(tmp_path):
    file_path = tmp_path / "nested" / "memory.txt"
    file_path.parent.mkdir()
    content = "用户喜欢喝乌龙茶。\n"

    assert file_write(file_path, content) is None
    assert file_read(file_path) == content


def test_file_write_replaces_existing_content(tmp_path):
    file_path = tmp_path / "memory.txt"
    file_path.write_text("old content", encoding="utf-8")

    file_write(file_path, "new content")

    assert file_read(file_path) == "new content"


def test_file_write_msg(tmp_path):
    file_path = tmp_path / "messages.txt"
    messages = [
        {"role": "system", "content": "请根据对话内容回答。"},
        {"role": "user", "content": "Alice 住在哪里？"},
        {"role": "assistant", "content": "她住在上海。"},
    ]

    assert file_write_msg(file_path, messages) is None
    assert file_read(file_path) == "系统：请根据对话内容回答。\n用户：Alice 住在哪里？\n助手：她住在上海。"
