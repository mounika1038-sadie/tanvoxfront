import requests
import time

SERVER_URL = "http://192.168.1.9:8000"  # adjust if running on emulator

# Simple helper to send multipart form mimicking expo FormData

def send_multipart():
    url = f"{SERVER_URL}/api/echo/"
    # identity_proof will be stored on the owner record in the backend
    # send a tiny valid PNG so ImageField validation passes
    import base64
    png_b64 = b'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGNgYAAAAAMAASsJTYQAAAAASUVORK5CYII='
    png_bytes = base64.b64decode(png_b64)
    files = {
        'identity_proof': ('id.png', png_bytes, 'image/png'),
        'property_document': ('prop.pdf', b'dummy prop', 'application/pdf'),
    }
    # use a timestamped email to avoid unique constraint collisions during repeated tests
    ts = int(time.time())
    data = {
        'owner_name': 'Test Owner',
        'owner_email': f'test+{ts}@example.com',
        'owner_phone': '9999999999',
        'owner_password': 'secret',
        'stay_type': 'commercial',
        'location': 'Somewhere',
        'bank_name': 'Bank',
        'ifsc': 'BANK0001',
        'account_no': '123456789',
        'property_name': 'Office',
        'usage': 'lease',
        # other scalar fields as needed
    }
    # retrieve csrf token first
    session = requests.Session()
    # call our explicit get-csrf view which returns JSON with the token
    resp = session.get(f"{SERVER_URL}/api/csrf-token/")
    if resp.status_code != 200:
        print("Failed to fetch CSRF token", resp.status_code, resp.text)
        return
    csrfToken = resp.json().get("csrfToken")
    headers = {'X-CSRFToken': csrfToken}
    r = session.post(url, data=data, files=files, headers=headers)
    print(r.status_code, r.text)

if __name__ == '__main__':
    send_multipart()
