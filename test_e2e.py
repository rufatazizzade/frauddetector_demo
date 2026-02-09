import requests
import time
import sys

BASE_URL = "http://localhost:8009/api/v1"

def test_api():
    print("Waiting for API to be ready...")
    # Simple retry loop
    for i in range(10):
        try:
            r = requests.get(f"http://localhost:8009/health")
            if r.status_code == 200:
                print("API is ready!")
                break
        except requests.exceptions.ConnectionError:
            time.sleep(2)
            print(f"Waiting... ({i+1}/10)")
    else:
        print("API failed to start.")
        sys.exit(1)

    # 1. Upload
    print("\n[1] Uploading Document...")
    # Create a dummy image file
    with open("test_doc.jpg", "wb") as f:
        f.write(b"fake_image_content_header_would_be_needed_normally_but_mock_cv_might_fail_if_strict")
        # To pass "magic" mime check we might need real header or disable check.
        # Let's write a minimal valid jpeg header if needed, or hope our validator is permissive/mocked?
        # Our validator uses python-magic. We need a real image or text file.
        # Let's create a text file mimicking an image if we can, or just a PDF?
        # The requirements said "MIME type validation (real image/PDF only)".
        # Let's try to write a tiny valid PDF header.
        f.write(b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n/Pages 2 0 R\n>>\nendobj\n2 0 obj\n<<\n/Type /Pages\n/Kids [3 0 R]\n/Count 1\n>>\nendobj\n3 0 obj\n<<\n/Type /Page\n/Parent 2 0 R\n/MediaBox [0 0 500 800]\n/Resources <<\n/Font <<\n/F1 4 0 R\n>>\n>>\n/Contents 5 0 R\n>>\nendobj\n4 0 obj\n<<\n/Type /Font\n/Subtype /Type1\n/BaseFont /Helvetica\n>>\nendobj\n5 0 obj\n<<\n/Length 44\n>>\nstream\nBT\n/F1 24 Tf\n100 100 Td\n(Hello World) Tj\nET\nendstream\nendobj\nxref\n0 6\n0000000000 65535 f\n0000000010 00000 n\n0000000060 00000 n\n0000000115 00000 n\n0000000280 00000 n\n0000000370 00000 n\ntrailer\n<<\n/Size 6\n/Root 1 0 R\n>>\nstartxref\n465\n%%EOF")
    
    files = {"file": ("test_doc.pdf", open("test_doc.jpg", "rb"), "application/pdf")}
    res = requests.post(f"{BASE_URL}/documents/upload", files=files)
    
    if res.status_code != 200:
        print(f"Upload failed: {res.text}")
        sys.exit(1)
        
    data = res.json()
    doc_id = data["document_id"]
    print(f"   Upload successful. ID: {doc_id}")
    
    # 2. Poll Status
    print("\n[2] Polling Status...")
    for _ in range(10):
        res = requests.get(f"{BASE_URL}/documents/{doc_id}")
        status = res.json()["status"]
        print(f"   Status: {status}")
        if status in ["completed", "failed"]:
            print(f"   Result: {res.json().get('risk_analysis')}")
            break
        time.sleep(2)
        
    # 3. Submit Feedback
    print("\n[3] Submitting Feedback...")
    feedback = {
        "actual_decision": "approve",
        "comments": "Automated test verification",
        "reviewer_id": "test_script"
    }
    res = requests.post(f"{BASE_URL}/admin/{doc_id}/feedback", json=feedback)
    print(f"   Feedback response: {res.json()}")

if __name__ == "__main__":
    test_api()
