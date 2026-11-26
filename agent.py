git --versionimport json
import re
import os
from dotenv import load_dotenv
load_dotenv()

def load_case(path="case_file.json"):
    with open(path, 'r') as f:
        return json.load(f)

def to_minutes(t):
    h, m = map(int, t.split(":"))
    return h * 60 + m

def get_theft_window(data):
    for clue in data['clues']:
        if 'window' in clue['text'].lower():
            times = re.findall(r"\d{1,2}:\d{2}", clue['text'])
            if len(times) >= 2:
                return to_minutes(times[0]), to_minutes(times[1])
    return None, None

def decode_cipher_tool(data):
    for clue in data['clues']:
        if 'cipher' in clue['text'].lower():
            shift = int(re.search(r"shift (\d+)", clue['text'].lower()).group(1))
            cipher = re.search(r": ([A-Z ]+)$", clue['text']).group(1).strip()
            decoded = "".join(" " if ch==" " else chr((ord(ch)-ord('A')-shift)%26+ord('A')) for ch in cipher)
            return cipher, decoded
    return None, None

def check_alibis(data, start, end):
    possible = []
    for name in data['suspects']:
        alibi = data['alibis'][name]
        travel = data['travel_minutes_to_scene'][alibi['place']]
        conf_from = to_minutes(alibi['confirmed_from'])
        conf_until = to_minutes(alibi['confirmed_until'])
        arrival = conf_until + travel
        covers = conf_from <= start and conf_until >= end
        if covers or arrival > end:
            print(f"❌ {name} BARI HAI")
        else:
            print(f"✅ {name} POSSIBLE HAI - {arrival//60:02d}:{arrival%60:02d} pe aa sakta tha")
            possible.append(name)
    return possible

def solve():
    data = load_case()
    start, end = get_theft_window(data)
    print(f"Theft Window: {start//60:02d}:{start%60:02d} - {end//60:02d}:{end%60:02d}")
    cipher, decoded = decode_cipher_tool(data)
    print(f"Cipher: {cipher} -> {decoded}")
    possible = check_alibis(data, start, end)
    print(f"\n🏆 FINAL ANSWER: CHOR HAI: {possible[0] if len(possible)==1 else possible}")

if __name__ == "__main__":
    solve()