from __future__ import annotations

import os


def file_read(path: str | os.PathLike[str]) -> str:
    """Read a UTF-8 encoded text file."""
    with open(path, encoding="utf-8") as file:
        return file.read()


def file_write(path: str | os.PathLike[str], content: str) -> None:
    """Write text to a UTF-8 encoded file, replacing any existing content."""
    with open(path, "w", encoding="utf-8") as file:
        file.write(content)


ROLE_LABELS = {
    "system": "系统",
    "user": "用户",
    "assistant": "助手",
}


def messages_to_str(messages: list[dict[str, str]]) -> str:
    """把消息列表转换成便于阅读和打印的文本。"""
    lines = []
    for message in messages:
        role = message.get("role", "unknown")
        content = message.get("content", "")
        label = ROLE_LABELS.get(role, role)
        lines.append(f"{label}：{content}")
    return "\n".join(lines)


def file_write_msg(path: str | os.PathLike[str], messages: list[dict[str, str]]) -> None:
    """把消息列表转换为文本并写入 UTF-8 文件。"""
    file_write(path, messages_to_str(messages))


if __name__ == "__main__":
    m = [
        {"role": "system", "content": "请根据对话内容回答。"},
        {"role": "user", "content": "Alice 住在哪里？"},
    ]

    print(messages_to_str(m))
