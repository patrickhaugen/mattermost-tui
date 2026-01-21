import re
import json

EMOJI_REGEX = re.compile(r"\"(?P<short>[\w\-_]+)\":\s+\"(?P<code>[a-fA-F0-9\-]+)\"")


def convert_unicode(input: str) -> str:
    def unicode(x: str):
        return chr(int(x, 16))

    return "".join(unicode(i) for i in input.split("-"))


def process():
    emojis = {}

    with open("emoji_Data.go", "r") as emoji_data:
        for line in emoji_data:
            if result := EMOJI_REGEX.search(line):
                emojis[result.group("short")] = convert_unicode(result.group("code"))
    with open("emojis.json", "w") as emoji_json:
        json.dump(emojis, emoji_json)
    with open("emojis.py", "w", encoding="utf-8") as emoji_py:
        emoji_py.write("EMOJIS = {\n")
        for k, v in emojis.items():
            emoji_py.write(f'\t"{k}":"{v}",\n')
        emoji_py.write("}\n")


if __name__ == "__main__":
    process()
