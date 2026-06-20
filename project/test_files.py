from tools.files import *

print(
    write_file(
        "sample.txt",
        "Hello\nWorld\nWeek 3"
    )
)

print(
    read_file(
        "sample.txt"
    )
)

print(
    list_files()
)

print(
    edit_file(
        "sample.txt",
        "replace",
        "World",
        "Research Agent"
    )
)

print(
    read_file(
        "sample.txt"
    )
)