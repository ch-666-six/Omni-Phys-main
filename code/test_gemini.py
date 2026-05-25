import requests

url = "https://model.sii.edu.cn/gemini/v1/chat/completions"
headers = {
    "Authorization": "Bearer c65d1b0f-1401-4107-b9bd-c259d7037cea",
    "Content-Type": "application/json"
}
data = {
    "model": "Gemini 2.5 Pro",
    "contents": [
        {
            "role": "user",
            "parts": [
                {
                    "text": "hello"
                }
            ]
        }
    ]
}

response = requests.post(url, headers=headers, json=data)
print(response.status_code)
print(response.text)