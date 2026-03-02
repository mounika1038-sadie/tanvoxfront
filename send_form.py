import requests

SERVER_URL = "http://127.0.0.1:8000"  # adjust if running on emulator

# Simple helper to send multipart form mimicking expo FormData

def send_multipart():
    url = f"{SERVER_URL}/api/echo/"
    files = {
        'identity_proof': ('id.txt', b'dummy identity', 'text/plain'),
        'property_document': ('prop.pdf', b'dummy prop', 'application/pdf'),
        # you can also include images if needed
        # 'images': ('img.jpg', open('some.jpg','rb'), 'image/jpeg')
    }
    data = {
        'owner_name': 'Test Owner',
        'owner_email': 'test@example.com',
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
