import requests
from bs4 import BeautifulSoup
from pathlib import Path
session = requests.Session()
arr = []
finallist=[]
for i in range(1,1000):
    arr.append("https://net"+str(i)+".cc")

for element in arr:
    try:
        response = requests.get(element,timeout =3)
        print(element,":",response.status_code ,"\n")
        finallist.append((element, response.status_code))
    except requests.exceptions.RequestException as e:
        continue
filepath = Path(__file__).resolve().parent / "links.txt"
with filepath.open("w", encoding="utf-8") as file:
    for key,data in finallist:
        file.write(f"{key}: {data}\n")
        if data == 200:
            
            try:
                response = session.get(key)
                html_content = response.text
                soup = BeautifulSoup(html_content, "html.parser")
                for tag in soup(["script","style","noscript"]):
                    tag.decompose()
                ui_text = soup.get_text(separator="\n", strip=True)
                if "NetMirror" in ui_text or "Sign in to access Unlimited Entertainment" in ui_text:
                    file.write("found at: "+key+"\n")
                    file.write("------------------------------------------------------------\n")
            except requests.exceptions.RequestException as e:
                print(f"Failed on second request for {key}: {e}", flush=True)
            file.write("------------------------------------------------------------\n")
        elif data == 403:
            
            
            cookie_data = [
                {
                    "name": "t_hash",
                    "value": "0756df030edf32062b6eed4a98ef219b%3A%3A1796201456%3A%3Ani",
                    "domain": ".net11.cc",
                    "path": "/",
                    "expires": "2027-03-01T11:30:56.851Z",
                    "size": 62,
                    "secure": False
                },
                {
                    "name": "t_hash_p",
                    "value": "1fb1df03bd03aaa6c307178c899d5070%3A%3A70533a297286b4a76d3c89e332fe86a3%3A%3A1796199370%3A%3Ani%3A%3Ap",
                    "domain": ".net11.cc",
                    "path": "/",
                    "expires": "2026-11-23T08:16:11.276Z",
                    "size": 109,
                    "secure": False
                },
                {
                    "name": "user_token",
                    "value": "0230b6510d42c336d2814b9f32c1dfb3",
                    "domain": ".net11.cc",
                    "path": "/",
                    "expires": "2027-12-26T10:58:00.492Z",
                    "size": 42,
                    "secure": False
                }
                ]
            for cookie in cookie_data:
                session.cookies.set(cookie["name"],cookie["value"],domain = cookie["domain"],path = cookie["path"])
            response = session.get(key)
            html_content = response.text
            soup = BeautifulSoup(html_content, "html.parser")
            for tag in soup(["script","style","noscript"]):
                tag.decompose()
            ui_text = soup.get_text(separator="\n", strip=True)
            print(ui_text)
            file.write(ui_text)
            if "Sign in to access Unlimited Entertainment.lower()" in ui_text or "NetMirror.lower()" in ui_text or "just a moment" in ui_text.lower():
                file.write("found at: "+key+"\n")
                file.write("------------------------------------------------------------\n")
            
        









