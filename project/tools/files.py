from pathlib import Path


def read_file(path, start_line=1, read_lines=50):

    try:

        file_path = Path(path)

        if not file_path.exists():
            return {
                "error": "File does not exist."
            }

        lines = file_path.read_text().splitlines()

        start_index = start_line - 1
        end_index = start_index + read_lines

        selected_lines = lines[start_index:end_index]

        numbered_lines = []

        for i, line in enumerate(
            selected_lines,
            start=start_line
        ):
            numbered_lines.append(
                f"{i}: {line}"
            )

        return {
            "content": "\n".join(numbered_lines),
            "has_more": end_index < len(lines)
        }

    except Exception as e:

        return {
            "error": str(e)
        }


def write_file(path, content):

    try:

        Path(path).write_text(content)

        return {
            "content": f"File written: {path}"
        }

    except Exception as e:

        return {
            "error": str(e)
        }


def list_files(directory="."):

    try:

        files = []

        for item in Path(directory).iterdir():

            files.append(
                str(item)
            )

        return {
            "content": files
        }

    except Exception as e:

        return {
            "error": str(e)
        }


def edit_file(
    path,
    operation,
    old_text="",
    new_text=""
):

    try:

        file_path = Path(path)

        if not file_path.exists():

            return {
                "error": "File does not exist."
            }

        content = file_path.read_text()

        if operation == "replace":

            updated = content.replace(
                old_text,
                new_text
            )

        elif operation == "delete":

            updated = content.replace(
                old_text,
                ""
            )

        elif operation == "append":

            updated = (
                content +
                "\n" +
                new_text
            )

        else:

            return {
                "error": "Unknown operation."
            }

        file_path.write_text(updated)

        return {
            "content": "File updated successfully."
        }

    except Exception as e:

        return {
            "error": str(e)
        }