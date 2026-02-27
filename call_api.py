"""Simple client script to POST JSON to the Django API endpoint."""
import requests


def main():
    url = "http://127.0.0.1:8000/api/echo/"
    payload = {"name": "Priya", "age": 27}

    resp = requests.post(url, json=payload)
    if resp.ok:
        print("response:", resp.json())
    else:
        print("error", resp.status_code, resp.text)


if __name__ == "__main__":
    main()
