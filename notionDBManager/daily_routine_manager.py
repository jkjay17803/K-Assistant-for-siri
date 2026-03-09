'''

                     ,---._         ,--.
                   .-- -.' \    ,--/  /|
                   |    |   :,---,': / '
                   :    ;   |:   : '/ /
                   :        ||   '   ,
                   |    :   :'   |  /
                   :         |   ;  ;
                   |    ;   |:   '   \
               ___ l         |   |    '
             /    /\    J   :'   : |.  \
            /  ../  `..-    ,|   | '_\.'
            \    \         ; '   : |
             \    \      ,'  ;   |,'
            "---....--'    '---'

'''

from dotenv import load_dotenv
import os
import requests

load_dotenv()

# COLOR CONST VARIABLE
RESET = "\033[0m"
LIGHT_RED = "\033[91m"
ORANGE = "\033[33m"
YELLOW = "\033[93m"
GREEN = "\033[92m"

def showPercent(percent):
    if percent >= 100:
        color = GREEN
    elif 70 <= percent < 100:
        color = YELLOW
    elif 40 <= percent < 70:
        color = ORANGE
    else:
        color = LIGHT_RED
    if percent >= 100:
        bar = "■■■■■■■■■■"
    elif 90 <= percent < 100:
        bar = "■■■■■■■■■□"
    elif 80 <= percent < 90:
        bar = "■■■■■■■■□□"
    elif 70 <= percent < 80:
        bar = "■■■■■■■□□□"
    elif 60 <= percent < 70:
        bar = "■■■■■■□□□□"
    elif 50 <= percent < 60:
        bar = "■■■■■□□□□□"
    elif 40 <= percent < 50:
        bar = "■■■■□□□□□□"
    elif 30 <= percent < 40:
        bar = "■■■□□□□□□□"
    elif 20 <= percent < 30:
        bar = "■■□□□□□□□□"
    elif 10 <= percent < 20:
        bar = "■□□□□□□□□□"
    else:
        bar = "□□□□□□□□□□"

    print(f"{color}{bar}{RESET}", end='')



os.system('cls')
NOTION_TOKEN = os.getenv('NOTION_API_KEY')
DATABASE_ID = "255463560c4d804f85dec9eb4396f74b"

headers = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28",
}

# load excepted "Not Started"
url = f"https://api.notion.com/v1/databases/{DATABASE_ID}/query"

query = {
    "filter": {
        "property": "Condition",
        "status": {
            "does_not_equal": "미완"
        }
    }
}
res = requests.post(url, headers=headers, json=query)

if res.status_code != 200:
    print("[!] Error:", res.status_code, res.json())
    exit()

pages = res.json().get("results", [])
page_count = int(len(pages))

if page_count == 0:
    print(f"{ORANGE}No pages found!{RESET}")
    exit(0)

# update to status
i = 0
for page in pages:
    i += 1
    page_id = page["id"]
    update_url = f"https://api.notion.com/v1/pages/{page_id}"

    data = {
        "properties": {
            "Condition": {
                "status": {
                    "name": "미완"
                }
            }
        }
    }

    response = requests.patch(update_url, headers=headers, json=data)
    if response.status_code == 200:
        os.system("cls")
        percent = (i / page_count) * 100
        showPercent(percent)
        print(f"     {percent:.1f}%..")
        print(f"- Updated {page_id}'s Status → 'Not Started'")
    else:
        print(f"[!] Failed {page_id}: {response.status_code}, {response.json()}")

os.system("cls")
print(f"{GREEN}■■■■■■■■■■{RESET}     100%")
print(f"[+] {GREEN}Update Finished{RESET}")
exit(0)