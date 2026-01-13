import requests
import os

# Test if the backend is responding


def test_backend():
    try:
        # Test the root endpoint
        response = requests.get("http://localhost:8002/")
        print(f"Root endpoint status: {response.status_code}")

        # Test if the API docs are accessible
        api_response = requests.get("http://localhost:8002/docs")
        print(f"API docs status: {api_response.status_code}")

        # Test static files
        css_response = requests.get("http://localhost:8002/static/styles.css")
        print(f"CSS file status: {css_response.status_code}")

        js_response = requests.get("http://localhost:8002/static/app.js")
        print(f"JS file status: {js_response.status_code}")

        if response.status_code == 200:
            print("\nThe backend is running and accessible!")
            print("Try accessing the application at: http://localhost:8002")
        else:
            print("\nThe backend might not be running properly.")
            print("Please ensure you've started the server with: python start_server.py")

    except requests.exceptions.ConnectionError:
        print("Cannot connect to the server. Please make sure:")
        print("1. The server is running (execute 'python start_server.py')")
        print("2. The server is running on port 8002")
        print("3. No firewall is blocking the connection")


if __name__ == "__main__":
    test_backend()
