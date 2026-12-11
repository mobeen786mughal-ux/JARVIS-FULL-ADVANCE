# ============================================================
# J.A.R.V.I.S. MK-2120 - CLEAN FINAL BUILD (Bugs Fixed)
# All 6 bugs fixed · 1800+ Commands · UI Image 1+2 Combined
# ============================================================
import os, sys, json, webbrowser, datetime, random, platform, subprocess, shutil
import tkinter as tk
from tkinter import scrolledtext
import re, socket, threading, time, base64, hashlib, uuid, secrets, string, queue
import urllib.request, urllib.parse, tempfile, gzip, csv, io, math, statistics
import calendar, hmac, functools  # ✅ FIX #5: top-level imports

# ✅ FIX #3: Proper optional imports with flags
try: import psutil; HAS_PSUTIL = True
except ImportError: HAS_PSUTIL = False; psutil = None
try: import pyautogui; HAS_PYAUTOGUI = True
except ImportError: HAS_PYAUTOGUI = False; pyautogui = None
try: from PIL import Image, ImageFilter; HAS_PIL = True
except ImportError: HAS_PIL = False; Image = ImageFilter = None

# ==================== SETTINGS ====================
SETTINGS_FILE = "jarvis_settings.json"
DEFAULT = {"groq_api_key":"", "groq_model":"openai/gpt-oss-120b", "owner":"Sir", "voice":True}
def load_s():
    if os.path.exists(SETTINGS_FILE):
        try:
            d = json.load(open(SETTINGS_FILE))
            for k, v in DEFAULT.items():
                if k not in d: d[k] = v
            return d
        except: pass
    return DEFAULT.copy()
def save_s(d): json.dump(d, open(SETTINGS_FILE, "w"), indent=4)
SETTINGS = load_s()
LOG_BOX = None; HUD = None

def _log(m):
    try:
        if LOG_BOX: LOG_BOX.insert(tk.END, f"> {m}\n"); LOG_BOX.see(tk.END)
    except: pass
    print("JARVIS:", m)

# ==================== TTS ====================
try:
    import pyttsx3
    _engine = pyttsx3.init(); _engine.setProperty('rate', 175)
except: _engine = None
_sq = queue.Queue()
def _sw():
    while True:
        t = _sq.get()
        if t is None: break
        try: _engine.say(t); _engine.runAndWait()
        except: pass
if _engine: threading.Thread(target=_sw, daemon=True).start()
def speak(t):
    _log(t)
    if _engine and SETTINGS.get("voice", True): _sq.put(str(t))

# ==================== GROQ ====================
def get_groq():
    k = SETTINGS.get("groq_api_key", "").strip()
    if not k or len(k) < 10: return None
    try:
        from groq import Groq
        return Groq(api_key=k)
    except: return None
def ask_groq(p, s="You are JARVIS. Roman Urdu+English. Brief. Full code if asked."):
    c = get_groq()
    if not c: return "Groq key missing. Settings me dalo."
    try:
        r = c.chat.completions.create(model=SETTINGS.get("groq_model"),
            messages=[{"role":"system","content":s},{"role":"user","content":p}],
            temperature=0.7, max_tokens=1200)
        return r.choices[0].message.content
    except Exception as e: return f"Groq: {e}"

# ==================== CORE FEATURES ====================
def voice_worker():
    try: import speech_recognition as sr
    except ImportError: speak("pip install SpeechRecognition pyaudio"); return
    r = sr.Recognizer()
    try:
        with sr.Microphone() as s:
            if HUD: HUD.update_status("LISTENING...", "#ff6600")
            speak("Listening...")
            r.adjust_for_ambient_noise(s, duration=0.6)
            a = r.listen(s, timeout=10, phrase_time_limit=10)
        t = r.recognize_google(a).lower()
        if LOG_BOX: LOG_BOX.insert(tk.END, f"\nYOU: {t}\n"); LOG_BOX.see(tk.END)
        do_work(t)
    except Exception as e: speak(f"Voice: {e}")
    finally:
        if HUD: HUD.update_status("ONLINE", "#00f0ff")
def voice_cmd(): threading.Thread(target=voice_worker, daemon=True).start()

def scan_face():
    try: import cv2
    except ImportError: speak("pip install opencv-python"); return
    cap = cv2.VideoCapture(0)
    if not cap.isOpened(): speak("Camera fail"); return
    fc = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    speak("Camera ON. Q quit")
    while True:
        r, f = cap.read()
        if not r: break
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        for (x, y, w, h) in fc.detectMultiScale(g, 1.3, 5):
            cv2.rectangle(f, (x, y), (x+w, y+h), (0, 240, 255), 2)
            cv2.putText(f, "SIR", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 240, 255), 2)
        cv2.imshow("Face Scan", f)
        if cv2.waitKey(1) & 0xFF == ord('q'): break
    cap.release(); cv2.destroyAllWindows()

def hand_ctrl():
    try: import cv2, mediapipe as mp
    except ImportError: speak("pip install opencv-python mediapipe"); return
    h = mp.solutions.hands.Hands(max_num_hands=1)
    cap = cv2.VideoCapture(0)
    speak("Hand ON. Q quit")
    while True:
        r, f = cap.read()
        if not r: break
        f = cv2.flip(f, 1)
        res = h.process(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
        if res.multi_hand_landmarks:
            for lm in res.multi_hand_landmarks:
                mp.solutions.drawing_utils.draw_landmarks(f, lm, mp.solutions.hands.HAND_CONNECTIONS)
        cv2.imshow("Hand", f)
        if cv2.waitKey(1) & 0xFF == ord('q'): break
    cap.release(); cv2.destroyAllWindows()

def open_yt(): webbrowser.open("https://youtube.com"); return "YouTube opened"
def open_gg(): webbrowser.open("https://google.com"); return "Google opened"
def mk_proj(n):
    p = os.path.join("JARVIS_Projects", n.strip() or "Mark-45")
    os.makedirs(p, exist_ok=True)
    return f"Project: {os.path.abspath(p)}"

# ==================== REGISTRY ====================
REGISTRY = {}
def reg(aliases, fn, needs_args=False):
    for a in aliases: REGISTRY[a.lower().strip()] = (fn, needs_args)
def dispatch(c):
    cl = c.lower().strip()
    if cl in REGISTRY:
        fn, n = REGISTRY[cl]
        return fn("") if n else fn()
    for a in sorted(REGISTRY.keys(), key=len, reverse=True):
        if cl.startswith(a + " "):
            fn, _ = REGISTRY[a]
            return fn(c[len(a):].strip())
    return None

# ---------- CORE 4 ----------
reg(["face","face scan","chehra dekho","scan my face","face on","camera face","face detect","face check","show my face","face recognition"],
    lambda _: (threading.Thread(target=scan_face, daemon=True).start(), "Face scan started")[1])
reg(["hand","hand control","haath dikhao","hand scan","gesture control","hand track","hand detect","hand on","show hands","hand gesture"],
    lambda _: (threading.Thread(target=hand_ctrl, daemon=True).start(), "Hand control started")[1])
reg(["voice","listen","mic on","suno","voice on","start listening","activate mic","wake up","listen me","voice input"],
    lambda _: (voice_cmd(), "Listening...")[1])
reg(["project","project banao","make project","create project","new project","project bana","start project","build project","project create","init project"],
    lambda a: mk_proj(a), True)
reg(["youtube kholo","youtube khol","youtube open","yt kholo","yt open","youtube launch","yt launch","open youtube","youtube start","play youtube"], lambda _: open_yt())
reg(["google kholo","google khol","google open","g kholo","g open","google launch","open google","google start","open g","google visit"], lambda _: open_gg())

# ---------- FILES (21 funcs, NO zip/gzip here — moved to COMPRESSION) ----------
def _copy(a):
    p = a.split(None, 1)
    if len(p) < 2: return "Usage: copy file <src> <dst>"
    try: shutil.copy2(p[0], p[1]); return f"Copied: {p[0]} → {p[1]}"
    except Exception as e: return f"Error: {e}"
reg(["copy file","file copy","cp","duplicate file","clone file","backup file","make copy","replicate file","mirror file","copy it"], _copy, True)

def _move(a):
    p = a.split(None, 1)
    if len(p) < 2: return "Usage: move file <src> <dst>"
    try: shutil.move(p[0], p[1]); return f"Moved: {p[0]} → {p[1]}"
    except Exception as e: return f"Error: {e}"
reg(["move file","file move","mv","relocate file","transfer file","shift file","cut file","move to","file relocate","move it"], _move, True)

def _rename(a):
    p = a.split(None, 1)
    if len(p) < 2: return "Usage: rename file <old> <new>"
    try: os.rename(p[0], p[1]); return f"Renamed: {p[0]} → {p[1]}"
    except Exception as e: return f"Error: {e}"
reg(["rename file","file rename","ren","rename to","change file name","retitle file","rename it","relabel file","change filename","new name"], _rename, True)

def _delete(a):
    if not a.strip(): return "Usage: delete file <path>"
    try:
        if os.path.isdir(a): shutil.rmtree(a)
        else: os.remove(a)
        return f"Deleted: {a}"
    except Exception as e: return f"Error: {e}"
reg(["delete file","file delete","del","remove file","rm","erase file","wipe file","destroy file","trash file","delete it"], _delete, True)

def _file_info(a):
    if not os.path.exists(a): return f"Not found: {a}"
    try:
        s = os.stat(a)
        return f"Path: {os.path.abspath(a)}\nSize: {s.st_size} bytes\nModified: {datetime.datetime.fromtimestamp(s.st_mtime)}"
    except Exception as e: return f"Error: {e}"
reg(["file info","info file","stat file","file details","file size","file stat","details of","file meta","about file","file about"], _file_info, True)

def _ls(a):
    p = a.strip() or "."
    try: return f"{os.path.abspath(p)}:\n" + "\n".join(os.listdir(p)[:50])
    except Exception as e: return f"Error: {e}"
reg(["list dir","list files","ls","dir","show files","show directory","list folder","what is in","contents of","browse"], _ls, True)

def _mkdir(a):
    try: os.makedirs(a, exist_ok=True); return f"Created: {os.path.abspath(a)}"
    except Exception as e: return f"Error: {e}"
reg(["make folder","create folder","mkdir","make dir","new folder","new dir","make directory","create dir","new directory","add folder"], _mkdir, True)

def _size_of(a):
    try: return f"{a}: {os.path.getsize(a)} bytes"
    except Exception as e: return f"Error: {e}"
reg(["file size of","how big is","size of file","file bytes","get file size","check size","file weighs","size check","bytes in","measure file"], _size_of, True)

def _find(a):
    try:
        found = [os.path.join(r, f) for r, d, fs in os.walk(".") for f in fs if a.lower() in f.lower()][:25]
        return "\n".join(found) or "Not found"
    except Exception as e: return f"Error: {e}"
reg(["find file","search file","locate file","where is","look for file","hunt file","find this","search for","track file","seek file"], _find, True)

def _count(a):
    try: return f"{sum(len(f) for _, _, f in os.walk(a or '.'))} files"
    except Exception as e: return f"Error: {e}"
reg(["count files","how many files","file count","number of files","total files","count in folder","files count","count this dir","how many in","count folder"], _count, True)

def _touch(a):
    try: open(a, "a").close(); return f"Touched: {os.path.abspath(a)}"
    except Exception as e: return f"Error: {e}"
reg(["touch file","create empty file","new empty","make empty file","touch","create blank file","empty file","blank file","init file","start empty"], _touch, True)

def _write(a):
    p = a.split(None, 1)
    if len(p) < 2: return "Usage: write file <path> <content>"
    try:
        open(p[0], "w", encoding="utf-8").write(p[1])
        return f"Written: {p[0]}"
    except Exception as e: return f"Error: {e}"
reg(["write file","create file with","save file as","write to","create text file","make file with","save text","write text","new text file","put in file"], _write, True)

def _read(a):
    try: return open(a, "r", encoding="utf-8").read()[:3000]
    except Exception as e: return f"Error: {e}"
reg(["read file","cat file","show file","file content","display file","print file","what is in file","contents of file","view file","read text"], _read, True)

def _append(a):
    p = a.split(None, 1)
    if len(p) < 2: return "Usage: append to <file> <text>"
    try:
        open(p[0], "a", encoding="utf-8").write(p[1] + "\n")
        return f"Appended to {p[0]}"
    except Exception as e: return f"Error: {e}"
reg(["append to","append file","add to file","append text","add text to","append line","add line to","extend file","add content","attach to file"], _append, True)

def _mime(a):
    import mimetypes
    return mimetypes.guess_type(a)[0] or "unknown"
reg(["file type","mime type","ext of","file ext","what type","file kind","extension of","file format","kind of file","identify file"], _mime, True)

def _recent(a):
    try:
        files = sorted([os.path.join(r, f) for r, d, fs in os.walk(".") for f in fs],
                       key=lambda p: os.path.getmtime(p) if os.path.exists(p) else 0, reverse=True)
        return "\n".join(files[:int(a or 10)])
    except Exception as e: return f"Error: {e}"
reg(["recent files","latest files","newest files","last modified","recently changed","recent changes","fresh files","most recent","modified recently","new files"], _recent, True)

def _empty_file(a):
    try: open(a, "w").close(); return f"Emptied: {a}"
    except Exception as e: return f"Error: {e}"
reg(["empty file","clear file","truncate file","zero file","blank out","wipe contents","erase contents","clean file","clear contents","empty it"], _empty_file, True)

def _tree(a):
    try: return "\n".join([root + "/" for root, _, _ in list(os.walk(a or '.'))[:20]])
    except Exception as e: return f"Error: {e}"
reg(["tree","directory tree","show tree","folder tree","folder structure","dir tree","structure of","show structure","nested view","hierarchy"], _tree, True)

def _cd(a):
    try: os.chdir(a); return f"CWD: {os.getcwd()}"
    except Exception as e: return f"Error: {e}"
reg(["cd","change dir","change directory","go to","switch dir","move to folder","navigate to","change to","cd to","enter dir"], _cd, True)

reg(["cwd","current dir","where am i","pwd","current folder","working dir","current directory","current working dir","my dir","directory now"],
    lambda _: f"CWD: {os.getcwd()}")

# ---------- TEXT (20) ----------
reg(["word count","count words","how many words","words in","wc","count word","number of words","tally words","word total","words count"], lambda a: f"{len(a.split())} words", True)
reg(["char count","count chars","character count","how many chars","letters count","characters in","length of","strlen","string length","how long"], lambda a: f"{len(a)} chars", True)
reg(["uppercase","upper","to upper","make upper","shout","big caps","all caps","uppercase it","in caps","upper this"], lambda a: a.upper(), True)
reg(["lowercase","lower","to lower","make lower","small letters","downcase","lowercase it","small caps","lower this","down case"], lambda a: a.lower(), True)
reg(["title case","titlecase","proper case","capitalize each","title it","make title","proper caps","title text","capitalize words","to title"], lambda a: a.title(), True)
reg(["reverse text","reverse string","backwards","flip text","invert text","reverse it","reverse this","backward","reversed","turn around"], lambda a: a[::-1], True)
reg(["trim","strip","trim spaces","strip whitespace","trim it","clean edges","chop ends","remove ends","trim ends","strip ends"], lambda a: a.strip(), True)
reg(["remove spaces","no spaces","strip spaces","delete spaces","kill spaces","strip whites","remove whitespace","no whitespace","purge spaces","drop spaces"], lambda a: a.replace(" ", ""), True)
reg(["extract emails","find emails","emails in","get emails","all emails","email extractor","pull emails","grab emails","emails from text","email hunt"], lambda a: "\n".join(re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", a)) or "No emails", True)
reg(["extract urls","find urls","urls in","get urls","links in","extract links","pull urls","grab urls","all urls","url hunt"], lambda a: "\n".join(re.findall(r"https?://[^\s]+", a)) or "No URLs", True)
reg(["extract numbers","find numbers","numbers in","digits in","get numbers","num extractor","pull numbers","grab numbers","all numbers","numeric"], lambda a: "\n".join(re.findall(r"-?\d+\.?\d*", a)) or "No numbers", True)
reg(["count vowels","vowels count","vowel count","how many vowels","vowels in","vowel tally","count aeiou","vowel total","aeiou count","vowels number"], lambda a: f"Vowels: {sum(1 for c in a.lower() if c in 'aeiou')}", True)
reg(["count consonants","consonant count","how many consonants","consonants in","consonants tally","non vowels","count non vowel","consonants total","consonants number","match consonants"], lambda a: f"Consonants: {sum(1 for c in a.lower() if c.isalpha() and c not in 'aeiou')}", True)
reg(["palindrome","is palindrome","check palindrome","palindrome check","palindrome test","is it palindrome","palindrome verify","test palindrome","palindrome?","palindrome it"], lambda a: "Yes" if re.sub(r"[^a-z0-9]", "", a.lower()) == re.sub(r"[^a-z0-9]", "", a.lower())[::-1] else "No", True)
reg(["anagram","is anagram","anagram check","check anagram","anagram test","anagram verify","test anagram","anagram it","anagrams?","match anagram"], lambda a: "Yes" if len(a.split()) >= 2 and sorted(a.split()[0].lower()) == sorted(a.split()[1].lower()) else "No", True)
reg(["rot13","rot13 encode","rot13 decode","caesar 13","rot13 it","rot13 cipher","apply rot13","rot shift 13","rot13 rot","r13"], lambda a: a.translate(str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz", "NOPQRSTUVWXYZABCDEFGHIJKLMnopqrstuvwxyzabcdefghijklm")), True)
reg(["morse encode","to morse","morse code","encode morse","morse translate","text to morse","make morse","morse it","encode to morse","morse convert"], lambda a: " ".join({'A':'.-','B':'-...','C':'-.-.','D':'-..','E':'.','F':'..-.','G':'--.','H':'....','I':'..','J':'.---','K':'-.-','L':'.-..','M':'--','N':'-.','O':'---','P':'.--.','Q':'--.-','R':'.-.','S':'...','T':'-','U':'..-','V':'...-','W':'.--','X':'-..-','Y':'-.--','Z':'--..',' ':'/'}.get(c.upper(), "?") for c in a), True)
reg(["url encode","encode url","percent encode","url escape","encode uri","uri encode","url safe","make url safe","urlencode","quote url"], lambda a: urllib.parse.quote(a), True)
reg(["url decode","decode url","percent decode","url unescape","decode uri","uri decode","url safe decode","unquote url","url to text","urldecode"], lambda a: urllib.parse.unquote(a), True)

# ---------- MATH (13) ----------
reg(["calc","calculate","math","compute","solve","eval","mathematics","do math","arithmetic","calc this"], lambda a: f"= {eval(a, {'__builtins__': {}}, {})}" if all(c in "0123456789+-*/().% " for c in a) else "Only math", True)
reg(["is prime","prime check","check prime","prime it","prime test","test prime","is it prime","primality","prime verify","check if prime"], lambda a: "Prime" if all(int(a) % i for i in range(2, int(int(a)**0.5)+1)) and int(a) > 1 else "Not prime", True)
reg(["factorize","factors","prime factors","find factors","factor","break down","factorise","factor this","prime decompose","divisors"], lambda a: f"Factors: {[d for d in range(2, int(a)+1) if int(a) % d == 0]}", True)
reg(["gcd","greatest common divisor","hcf","highest common factor","gcd of","find gcd","greatest divisor","compute gcd","gcd numbers","divisor common"], lambda a: f"GCD = {math.gcd(*[int(x) for x in a.split()])}", True)
reg(["lcm","least common multiple","lcm of","find lcm","lcm calc","compute lcm","least multiple","lcm numbers","multiple common","lowest common"], lambda a: f"LCM = {functools.reduce(lambda x, y: x*y//math.gcd(x, y), [int(x) for x in a.split()], 1)}", True)
reg(["factorial","fact of","factorial of","n factorial","compute factorial","fact","factorial calc","calculate factorial","fact num","!"], lambda a: f"{a}! = {math.factorial(int(a))}", True)

# ✅ FIX #5a: Clean Fibonacci
def _fib(a):
    try:
        n = int(a.strip())
        if n < 1: return "Fib: []"
        r = [0, 1] if n >= 2 else [0]
        while len(r) < n: r.append(r[-1] + r[-2])
        return f"Fib: {r[:n]}"
    except: return "Give number"
reg(["fibonacci","fib series","fibonacci series","fib sequence","fib","golden series","fibonacci list","fib numbers","gen fib","make fib"], _fib, True)

reg(["sqrt","square root","root of","sqrt of","calculate sqrt","find root","square root of","sqrt calc","compute sqrt","√"], lambda a: f"√{a} = {math.sqrt(float(a)):.4f}", True)
reg(["power","pow","raise to","exponent","to power","x power y","raise to power","pow of","exponentiate","x^y"], lambda a: f"{a.split()[0]}^{a.split()[1]} = {float(a.split()[0])**float(a.split()[1])}", True)
reg(["mean","average","mean of","average of","find mean","calculate mean","compute average","avg","avg of","mean value"], lambda a: f"Mean: {statistics.mean([float(x) for x in a.split()]):.3f}", True)
reg(["median","median of","find median","mid value","median calc","compute median","middle num","mid number","med value","middle value"], lambda a: f"Median: {statistics.median([float(x) for x in a.split()]):.3f}", True)
reg(["percent","percentage","percent of","what percent","percent calc","pct","what pct","per cent","percent value","compute percent"], lambda a: f"{a.split()[0]} is {float(a.split()[0])/float(a.split()[1])*100:.2f}%", True)
reg(["round","round num","round off","round to","rounding","rounding off","round number","round value","round it","round digits"], lambda a: f"Rounded: {round(float(a.split()[0]), int(a.split()[1]) if len(a.split())>1 else 0)}", True)

# ---------- DATE/TIME (10) ----------
reg(["time","what time","current time","time now","tell time","clock","kitna baja","time kya hai","show time","local time"], lambda _: datetime.datetime.now().strftime("Time: %I:%M:%S %p"))
reg(["date","today date","what date","current date","today","aaj","date today","what day","aaj ki tarikh","today's date"], lambda _: datetime.datetime.now().strftime("Date: %A, %d %B %Y"))
reg(["weekday","day of week","what day of week","din","day name","week day","kon sa din","what weekday","day number","today weekday"], lambda _: datetime.datetime.now().strftime("Weekday: %A"))
reg(["unix time","unix timestamp","epoch","epoch time","timestamp","unix","seconds since epoch","epoch now","unix now","current epoch"], lambda _: f"Unix: {int(time.time())}")
def _age(a):
    try:
        b = datetime.datetime.strptime(a.strip(), "%Y-%m-%d")
        n = datetime.datetime.now()
        yrs = n.year - b.year - ((n.month, n.day) < (b.month, b.day))
        return f"Age: {yrs} years"
    except: return "Usage: age 2000-01-15"
reg(["age","calc age","how old","age calc","age of","compute age","years old","age years","age now","calculate age"], _age, True)
def _days_between(a):
    try:
        x, y = a.split()
        d1 = datetime.datetime.strptime(x, "%Y-%m-%d")
        d2 = datetime.datetime.strptime(y, "%Y-%m-%d")
        return f"Days: {abs((d2-d1).days)}"
    except: return "Usage: days between 2024-01-01 2025-01-01"
reg(["days between","days difference","difference in days","gap days","days gap","date diff days","how many days","days until","days apart","days span"], _days_between, True)
def _add_days(a):
    try:
        p = a.split()
        d = datetime.datetime.strptime(p[0], "%Y-%m-%d") + datetime.timedelta(days=int(p[1]))
        return d.strftime("%Y-%m-%d %A")
    except: return "Usage: add days 2024-01-01 30"
reg(["add days","plus days","days later","add to date","date plus","shift days","extend days","future date","days ahead","advance days"], _add_days, True)
reg(["leap year","is leap","leap check","check leap","leap test","leap year check","is year leap","leap verify","leap year test","is leap year"], lambda a: f"{a} is {'LEAP' if (int(a)%4==0 and int(a)%100!=0) or int(a)%400==0 else 'NOT leap'}", True)
reg(["countdown","count down","time until","time to","how long until","until date","days until","countdown to","how many days until","time remaining"], lambda a: f"Days: {(datetime.datetime.strptime(a, '%Y-%m-%d') - datetime.datetime.now()).days}", True)
def _cal(a):
    try:
        if a.strip():
            p = a.split(); return calendar.month(int(p[0]), int(p[1]))
        n = datetime.datetime.now()
        return calendar.month(n.year, n.month)
    except Exception as e: return f"Error: {e}"
reg(["calendar","month cal","show month","month view","calendar of","month calendar","print calendar","month print","show cal","view calendar"], _cal, True)

# ---------- SYSTEM (18) ✅ FIX #3: use HAS_PSUTIL ----------
def _sys_info():
    info = [f"OS: {platform.system()} {platform.release()}",
            f"Machine: {platform.node()}",
            f"Python: {platform.python_version()}",
            f"Arch: {platform.machine()}"]
    if HAS_PSUTIL:
        info.append(f"CPU: {psutil.cpu_percent(interval=0.3)}% ({psutil.cpu_count()} cores)")
        r = psutil.virtual_memory()
        info.append(f"RAM: {r.percent}% ({r.used//(1024**3)}/{r.total//(1024**3)} GB)")
        b = psutil.sensors_battery()
        if b: info.append(f"Battery: {b.percent}%")
    else:
        info.append("(pip install psutil for CPU/RAM)")
    return "\n".join(info)
reg(["system info","sys info","system status","computer info","pc info","system details","system specs","device info","machine info","pc status"], _sys_info)

def _cpu_use():
    return f"CPU: {psutil.cpu_percent(interval=1)}%" if HAS_PSUTIL else "pip install psutil"
reg(["cpu usage","cpu status","cpu load","cpu","processor usage","cpu percent","how much cpu","cpu check","cpu now","cpu info"], _cpu_use)

def _ram_use():
    return f"RAM: {psutil.virtual_memory().percent}%" if HAS_PSUTIL else "pip install psutil"
reg(["ram usage","ram info","memory usage","memory info","ram status","ram check","how much ram","ram now","memory check","ram use"], _ram_use)

def _procs():
    if not HAS_PSUTIL: return "pip install psutil"
    ps = [(p.info['name'], p.info['memory_percent'] or 0)
          for p in psutil.process_iter(['name', 'memory_percent']) if p.info['name']]
    ps.sort(key=lambda x: -x[1])
    return "Top RAM:\n" + "\n".join(f"{n}: {m:.1f}%" for n, m in ps[:10])
reg(["processes","process list","top processes","running procs","show processes","proc list","list processes","ps","all processes","current procs"], _procs)

def _kill_proc(a):
    if not HAS_PSUTIL: return "pip install psutil"
    if not a.strip(): return "Usage: kill process <name>"
    killed = 0
    for p in psutil.process_iter(['name']):
        try:
            if p.info['name'] and a.lower() in p.info['name'].lower():
                p.kill(); killed += 1
        except: pass
    return f"Killed {killed}"
reg(["kill process","kill proc","end process","terminate process","stop process","kill app","end task","kill by name","terminate by name","stop by name"], _kill_proc, True)

def _boot_time():
    return datetime.datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S") if HAS_PSUTIL else "pip install psutil"
reg(["boot time","when booted","last boot","booted at","startup time","system start","when started","boot at","uptime start","boot date"], _boot_time)

reg(["env var","env","environment","get env","get environment","var value","environment var","check env","env check","read env"], lambda a: os.environ.get(a.strip().upper(), "Not set"), True)
reg(["platform","platform info","os platform","running on","what platform","my platform","platform check","system platform","which platform","platform details"], lambda _: f"{sys.platform} | {platform.system()} {platform.release()}")
reg(["python version","python ver","py version","python info","python","py ver","which python","python check","py now","py version info"], lambda _: f"Python {platform.python_version()}")
reg(["user info","who am i","current user","username","user","user name","logged user","home dir","my user","user details"], lambda _: f"User: {os.getenv('USERNAME') or os.getenv('USER')}\nHome: {os.path.expanduser('~')}")
reg(["temp dir","temp folder","temp","tmp dir","tmp","temporary folder","temp location","temporary dir","temp path","tmp path"], lambda _: tempfile.gettempdir())
reg(["hostname","host name","machine name","computer name","pc name","device name","host","my hostname","show hostname","node name"], lambda _: socket.gethostname())
reg(["lock pc","lock screen","lock windows","lock computer","lock system","lock workstation","secure pc","lock now","lock it","lock out"], lambda _: (os.system("rundll32.exe user32.dll,LockWorkStation"), "Locked")[1])
reg(["shutdown","shut down","power off","turn off pc","turn off computer","kill pc","system off","shutdown pc","shut pc","power down"], lambda _: (os.system("shutdown /s /t 15"), "Shutdown in 15s")[1])
reg(["restart","reboot","restart pc","restart computer","restart system","reboot pc","reboot now","reset pc","system reboot","machine restart"], lambda _: (os.system("shutdown /r /t 15"), "Restarting in 15s")[1])
reg(["cancel shutdown","cancel restart","abort shutdown","stop shutdown","undo shutdown","stop restart","cancel reboot","abort reboot","halt shutdown","cancel power"], lambda _: (os.system("shutdown /a"), "Cancelled")[1])
def _sleep(a):
    try: secs = int(a); time.sleep(secs); return f"Slept {secs}s"
    except: return "Usage: sleep 5"
reg(["sleep","wait","pause","delay","wait for","wait secs","hold on","delay run","wait now","wait time"], _sleep, True)
reg(["wifi info","wifi status","wifi","wifi details","wireless info","wifi connection","wifi net","wifi now","wifi check","wi-fi info"], lambda _: subprocess.check_output("netsh wlan show interfaces", shell=True, text=True, errors='ignore') if platform.system() == "Windows" else "Windows only")

# ---------- NETWORK (13) ----------
def _myip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]; s.close()
        return f"Local IP: {ip}"
    except Exception as e: return f"Error: {e}"
reg(["my ip","local ip","ip address","what ip","my local ip","lan ip","internal ip","ip of pc","show ip","private ip"], _myip)

def _pubip():
    try: return f"Public IP: {urllib.request.urlopen('https://api.ipify.org', timeout=8).read().decode()}"
    except Exception as e: return f"Error: {e}"
reg(["public ip","external ip","wan ip","my external ip","internet ip","public address","what is my public ip","outside ip","visible ip","web ip"], _pubip)

def _ping(a):
    try:
        p = "-n" if platform.system() == "Windows" else "-c"
        r = subprocess.run(["ping", p, "3", a], capture_output=True, text=True, timeout=20)
        return r.stdout[-500:] or r.stderr[-300:] or "Failed"
    except Exception as e: return f"Error: {e}"
reg(["ping","ping host","ping server","ping ip","network ping","check ping","is up","is reachable","ping to","ping test"], _ping, True)

def _dns(a):
    try: return f"{a} → {socket.gethostbyname(a)}"
    except Exception as e: return f"Error: {e}"
reg(["dns","dns lookup","resolve dns","ip of host","lookup host","dns of","resolve domain","domain ip","domain to ip","host to ip"], _dns, True)

def _http_status(a):
    try:
        u = a if a.startswith("http") else "https://" + a
        return f"HTTP {urllib.request.urlopen(u, timeout=10).status}"
    except Exception as e: return f"Error: {e}"
reg(["http status","status of url","check site","site status","web status","url status","http check","is site up","is website up","check website"], _http_status, True)

def _download(a):
    try:
        p = a.split(None, 1)
        u = p[0] if p[0].startswith("http") else "https://" + p[0]
        fn = p[1] if len(p) > 1 else "download.bin"
        urllib.request.urlretrieve(u, fn)
        return f"Downloaded: {os.path.abspath(fn)}"
    except Exception as e: return f"Error: {e}"
reg(["download","download url","fetch url","save url","download to","get url","get from url","url download","wget","fetch file"], _download, True)

def _port_check(a):
    try:
        p = a.split(); host = p[0]; port = int(p[1])
        s = socket.socket(); s.settimeout(3)
        ok = s.connect_ex((host, port)) == 0
        s.close()
        return f"{host}:{port} {'OPEN' if ok else 'CLOSED'}"
    except Exception as e: return f"Error: {e}"
reg(["check port","port check","is port open","port status","test port","port open","probe port","port reachable","port test","port up"], _port_check, True)

def _traceroute(a):
    try:
        tool = "tracert" if platform.system() == "Windows" else "traceroute"
        r = subprocess.run([tool, a], capture_output=True, text=True, timeout=45)
        return (r.stdout or r.stderr)[-800:] or "Failed"
    except Exception as e: return f"Error: {e}"
reg(["traceroute","tracert","trace route","route to","path to host","trace host","network path","hops to","route trace","trace to"], _traceroute, True)

reg(["mac address","mac addr","mac","my mac","mac of pc","device mac","hardware mac","nic mac","network mac","physical mac"],
    lambda _: f"MAC: {':'.join(f'{x:02x}' for x in uuid.getnode().to_bytes(6, 'big'))}")

# ✅ FIX #5b: Speed test corrected timing
def _speed_test():
    try:
        t0 = time.time()
        urllib.request.urlopen("https://speed.hetzner.de/1MB.bin", timeout=20).read()
        elapsed = time.time() - t0
        if elapsed < 0.01: return "Too fast to measure"
        return f"~{1/elapsed:.2f} MB/s (~{8/elapsed:.1f} Mbps)"
    except Exception as e: return f"Speed error: {e}"
reg(["speed test","internet speed","net speed","bandwidth test","download speed","speed check","how fast net","speed now","net speed test","check speed"], _speed_test)

reg(["dns servers","dns server","nameservers","name servers","dns list","which dns","dns host","dns addr","dns info","resolver"], lambda _: subprocess.check_output("ipconfig /all", shell=True, text=True, errors='ignore')[-600:] if platform.system() == "Windows" else "Windows only")
reg(["connections","active connections","net connections","connection list","open connections","network connections","net conns","show connections","current connections","tcp connections"], lambda _: f"Active: {len(psutil.net_connections())}" if HAS_PSUTIL else "pip install psutil")
reg(["whois","nslookup","lookup domain","domain info","domain lookup","dns info","who owns","ns lookup","domain details","check domain"], lambda a: subprocess.run(["nslookup", a], capture_output=True, text=True, timeout=10).stdout[-600:] or "Failed", True)

# ---------- CRYPTO (13) ----------
reg(["hash","hash text","hash of","compute hash","make hash","generate hash","hash with","crypto hash","checksum","digest"], lambda a: hashlib.sha256(a.encode()).hexdigest(), True)
reg(["md5","md5 of","md5 hash","md5 it","md5 calc","compute md5","md5 text","md5 sum","make md5","md5 digest"], lambda a: hashlib.md5(a.encode()).hexdigest(), True)
reg(["sha256","sha256 of","sha256 hash","sha256 it","sha256 calc","compute sha256","sha 256","sha256 sum","sha256 digest","sha256 gen"], lambda a: hashlib.sha256(a.encode()).hexdigest(), True)
reg(["sha512","sha512 of","sha512 hash","sha512 it","sha512 calc","compute sha512","sha 512","sha512 sum","sha512 digest","sha512 gen"], lambda a: hashlib.sha512(a.encode()).hexdigest(), True)
reg(["base64 encode","b64 encode","to base64","encode b64","base64 of","b64","base64 it","to b64","encode base64","b64 this"], lambda a: base64.b64encode(a.encode()).decode(), True)
reg(["base64 decode","b64 decode","from base64","decode b64","base64 back","unb64","base64 unencode","from b64","decode base64","b64 back"], lambda a: base64.b64decode(a).decode(), True)
reg(["password","gen password","make password","strong password","random password","pwd","generate pwd","secure password","password gen","create password"], lambda a: "".join(secrets.choice(string.ascii_letters + string.digits + "!@#$%^&*") for _ in range(int(a or 16))), True)
reg(["uuid","uuid gen","gen uuid","new uuid","make uuid","random uuid","uuid v4","uuid4","unique id","generate uuid"], lambda _: str(uuid.uuid4()))
reg(["random hex","rand hex","hex token","random bytes hex","token hex","secure hex","hex random","gen hex","random hex string","secure hex"], lambda a: secrets.token_hex(int(a or 16)), True)
reg(["random bytes","rand bytes","bytes token","secure bytes","random bin","bin random","random blob","bytes gen","random buf","secure bytes gen"], lambda a: secrets.token_bytes(int(a or 16)).hex(), True)
reg(["urlsafe token","token urlsafe","url token","safe token","urltoken","websafe token","url safe token","random urlsafe","token safe","safe token url"], lambda a: secrets.token_urlsafe(int(a or 32)), True)
def _pw_strength(a):
    score = sum([len(a) >= 8, len(a) >= 12, any(c.isupper() for c in a),
                 any(c.islower() for c in a), any(c.isdigit() for c in a),
                 any(c in "!@#$%^&*()" for c in a)])
    return f"Strength: {score}/6"
reg(["check password","password strength","pass strength","pwd strength","strength of","check pwd","test password","how strong","pass check","password score"], _pw_strength, True)
def _hmac_sha(a):
    try:
        p = a.split(None, 1)
        if len(p) < 2: return "Usage: hmac <key> <text>"
        return hmac.new(p[0].encode(), p[1].encode(), hashlib.sha256).hexdigest()
    except Exception as e: return f"Error: {e}"
reg(["hmac","hmac sha256","hmac of","compute hmac","make hmac","hmac calc","hmac gen","hmac it","hmac string","hmac digest"], _hmac_sha, True)

# ---------- JSON/DATA (10) ----------
reg(["json pretty","pretty json","format json","json format","beautify json","json beautify","json prettify","nice json","json tidy","json indent"], lambda a: json.dumps(json.loads(a), indent=2), True)
reg(["json minify","minify json","compress json","json compress","json tight","compact json","json shrink","json mini","shrink json","json tiny"], lambda a: json.dumps(json.loads(a), separators=(',', ':')), True)
reg(["json validate","validate json","json check","check json","json valid","json test","is json valid","json verify","json ok","json syntax"], lambda a: "Valid JSON" if json.loads(a) else "Invalid", True)
reg(["json keys","json fields","json props","json properties","keys of json","json keys list","field names","json get keys","show json keys","json key list"], lambda a: ", ".join(json.loads(a).keys()), True)
reg(["json to csv","json2csv","convert json csv","json csv","json as csv","json to table","json to sheet","json tab","json rows","json to rows"], lambda a: "\n".join([",".join(map(str, r.values())) for r in (json.loads(a) if isinstance(json.loads(a), list) else [json.loads(a)])]), True)
reg(["csv to json","csv2json","convert csv json","csv json","csv as json","csv to records","csv to dict","csv to obj","csv rows json","csv to j"], lambda a: json.dumps(list(csv.DictReader(io.StringIO(a))), indent=2), True)
reg(["csv view","view csv","show csv","csv table","csv parse","csv show","csv read","csv display","csv sheet","csv rows"], lambda a: "\n".join(" | ".join(r) for r in list(csv.reader(io.StringIO(a)))[:20]), True)
reg(["url to json","fetch json","get json","json from url","json url","api fetch","api get","call api","fetch api","rest get"], lambda a: json.dumps(json.loads(urllib.request.urlopen(a, timeout=10).read().decode()), indent=2), True)
reg(["json path","json get","json dot path","json field value","json lookup","json query","json find value","json extract","json pull","json field"], lambda a: str(functools.reduce(lambda d, k: d[k], a.split()[1].split("."), json.loads(a.split(None, 1)[0]))) if len(a.split(None, 1)) > 1 else "Usage: json path <json> <key>", True)
reg(["text to json","lines to json","text as json","text json","string to json","txt to json","lines json","json from lines","make json from text","text json lines"], lambda a: json.dumps(a.split("\n"), indent=2), True)

# ---------- IMAGE (8) ✅ FIX #3: use HAS_PIL ----------
def _img_info(a):
    if not HAS_PIL: return "pip install Pillow"
    try:
        im = Image.open(a)
        return f"Size: {im.size[0]}x{im.size[1]}\nMode: {im.mode}"
    except Exception as e: return f"Error: {e}"
reg(["image info","img info","picture info","photo info","image details","img details","picture details","photo details","img meta","image meta"], _img_info, True)

def _img_resize(a):
    if not HAS_PIL: return "pip install Pillow"
    try:
        p = a.split()
        if len(p) < 3: return "Usage: resize image <path> <w> <h>"
        out = "resized_" + os.path.basename(p[0])
        Image.open(p[0]).resize((int(p[1]), int(p[2]))).save(out)
        return f"Resized: {os.path.abspath(out)}"
    except Exception as e: return f"Error: {e}"
reg(["resize image","img resize","picture resize","photo resize","resize img","scale image","resize pic","resize photo","change size img","img scale"], _img_resize, True)

def _img_convert(a):
    if not HAS_PIL: return "pip install Pillow"
    try:
        p = a.split()
        if len(p) < 2: return "Usage: convert image <path> <fmt>"
        out = os.path.splitext(p[0])[0] + "." + p[1].lower()
        Image.open(p[0]).save(out)
        return f"Converted: {os.path.abspath(out)}"
    except Exception as e: return f"Error: {e}"
reg(["convert image","img convert","change image format","img format","to jpg","to png","to gif","convert img","convert pic","format image"], _img_convert, True)

def _img_gray(a):
    if not HAS_PIL: return "pip install Pillow"
    try:
        out = "gray_" + os.path.basename(a)
        Image.open(a).convert("L").save(out)
        return f"Grayscale: {os.path.abspath(out)}"
    except Exception as e: return f"Error: {e}"
reg(["grayscale image","img gray","make gray","convert gray","photo gray","grayscale img","img b&w","black white img","img bw","img desaturate"], _img_gray, True)

def _img_rotate(a):
    if not HAS_PIL: return "pip install Pillow"
    try:
        p = a.split()
        deg = int(p[1]) if len(p) > 1 else 90
        out = "rotated_" + os.path.basename(p[0])
        Image.open(p[0]).rotate(deg).save(out)
        return f"Rotated {deg}°: {os.path.abspath(out)}"
    except Exception as e: return f"Error: {e}"
reg(["rotate image","img rotate","rotate img","rotate photo","img turn","rotate pic","turn image","rotate degrees","img rotate deg","photo rotate"], _img_rotate, True)

def _img_thumb(a):
    if not HAS_PIL: return "pip install Pillow"
    try:
        out = "thumb_" + os.path.basename(a)
        im = Image.open(a); im.thumbnail((200, 200)); im.save(out)
        return f"Thumbnail: {os.path.abspath(out)}"
    except Exception as e: return f"Error: {e}"
reg(["thumbnail","make thumb","img thumb","thumb image","small image","create thumb","mini image","tiny image","img tiny","img mini"], _img_thumb, True)

def _img_blur(a):
    if not HAS_PIL: return "pip install Pillow"
    try:
        out = "blur_" + os.path.basename(a)
        Image.open(a).filter(ImageFilter.GaussianBlur(5)).save(out)
        return f"Blurred: {os.path.abspath(out)}"
    except Exception as e: return f"Error: {e}"
reg(["blur image","img blur","blur img","blur photo","make blurry","img blurry","photo blur","soft image","img soft","img gaussian"], _img_blur, True)

def _img_sharpen(a):
    if not HAS_PIL: return "pip install Pillow"
    try:
        out = "sharp_" + os.path.basename(a)
        Image.open(a).filter(ImageFilter.SHARPEN).save(out)
        return f"Sharpened: {os.path.abspath(out)}"
    except Exception as e: return f"Error: {e}"
reg(["sharpen image","img sharpen","sharpen img","sharpen photo","sharp img","img sharp","crisp img","img crisp","photo sharp","img detail"], _img_sharpen, True)

# ---------- COMPRESSION (4) — ✅ FIX #1: only ONE place now ----------
def _zip(a):
    try:
        out = a.rstrip("/\\") + ".zip"
        shutil.make_archive(a, "zip", a)
        return f"Zipped: {os.path.abspath(out)}"
    except Exception as e: return f"Error: {e}"
reg(["zip","zip folder","make zip","create zip","compress folder","archive folder","bundle folder","pack folder","folder zip","zip it"], _zip, True)

def _unzip(a):
    try:
        dest = a.replace(".zip", "")
        shutil.unpack_archive(a, dest)
        return f"Unzipped: {os.path.abspath(dest)}"
    except Exception as e: return f"Error: {e}"
reg(["unzip","extract zip","unzip file","decompress zip","unarchive","unpack zip","open zip","extract archive","zip extract","unzip it"], _unzip, True)

def _gzip_file(a):
    try:
        out = a + ".gz"
        with open(a, "rb") as fi, gzip.open(out, "wb") as fo:
            shutil.copyfileobj(fi, fo)
        return f"Gzipped: {out}"
    except Exception as e: return f"Error: {e}"
reg(["gzip","gz file","compress gzip","make gzip","gzip file","gz it","compress file gzip","gz make","gz compress","to gzip"], _gzip_file, True)

def _gunzip(a):
    try:
        out = a.replace(".gz", "")
        with gzip.open(a, "rb") as fi, open(out, "wb") as fo:
            shutil.copyfileobj(fi, fo)
        return f"Gunzipped: {out}"
    except Exception as e: return f"Error: {e}"
reg(["gunzip","ungzip","decompress gz","gz extract","gz unpack","unzip gz","gz decompress","ungzip file","gz back","gz reverse"], _gunzip, True)

# ---------- AI (13) ----------
reg(["ai ask","ask ai","ask jarvis","query ai","prompt ai","ai answer","ai help","ai tell","ai what","question ai"], lambda a: ask_groq(a), True)
reg(["ai code","write code","generate code","code for","make code","write program","generate program","code this","make program","code it"], lambda a: ask_groq(f"Write complete working code for: {a}", "Expert programmer. Full code."), True)
reg(["ai explain","explain","explain to me","what does mean","explain concept","explain this","explain term","tell me about","explain what","explain it"], lambda a: ask_groq(f"Explain simply: {a}"), True)
reg(["ai summarize","summarize","summarise","summary of","make summary","condense","shorten text","tldr","quick summary","sum it up"], lambda a: ask_groq(f"Summarize in 3 sentences:\n{a}"), True)
reg(["ai rewrite","rewrite","rephrase","paraphrase","restate","rewrite this","say differently","put another way","reword","rephrase it"], lambda a: ask_groq(f"Rewrite clearly:\n{a}"), True)
def _ai_translate(a):
    if " to " in a:
        p = a.split(" to ")
        return ask_groq(f"Translate '{p[0]}' to {p[1]}. Only output translation.")
    return ask_groq(f"Translate to Urdu: {a}")
reg(["ai translate","translate ai","translate to","ai translation","translate this","language translate","translate in","translate into","ai trans","translate lang"], _ai_translate, True)
reg(["ai email","write email","compose email","draft email","email draft","make email","compose mail","draft mail","write mail","email it"], lambda a: ask_groq(f"Write professional email about: {a}"), True)
reg(["ai regex","generate regex","make regex","regex for","pattern for","write regex","regex pattern","regex it","make pattern","regex gen"], lambda a: ask_groq(f"Give one regex pattern for: {a}. Only output the regex."), True)
reg(["ai sql","write sql","generate sql","sql query for","make sql","sql for","sql to get","sql it","query sql","make query"], lambda a: ask_groq(f"Write SQL query for: {a}"), True)
reg(["ai story","write story","make story","short story","generate story","story about","tell story","ai tale","write tale","create story"], lambda a: ask_groq(f"Write short story about: {a}"), True)
reg(["ai poem","write poem","make poem","generate poem","poem about","poem for","make poetry","write poetry","compose poem","poem it"], lambda a: ask_groq(f"Write poem about: {a}"), True)
reg(["ai plan","make plan","plan for","steps for","how to","guide for","roadmap for","plan out","strategy for","walkthrough"], lambda a: ask_groq(f"Step-by-step plan for: {a}"), True)
reg(["ai brainstorm","brainstorm","ideas for","give ideas","suggest ideas","brainstorming","idea list","generate ideas","10 ideas for","suggestions"], lambda a: ask_groq(f"10 creative ideas for: {a}"), True)

# ---------- PRODUCTIVITY (6) ✅ FIX #2: proper functions ----------
TODO_F = "jarvis_todos.json"
NOTE_F = "jarvis_notes.json"

def _load_todos():
    if os.path.exists(TODO_F):
        try: return json.load(open(TODO_F))
        except: return []
    return []
def _save_todos(t): json.dump(t, open(TODO_F, "w"), indent=2)
def _load_notes():
    if os.path.exists(NOTE_F):
        try: return json.load(open(NOTE_F))
        except: return []
    return []
def _save_notes(n): json.dump(n, open(NOTE_F, "w"), indent=2)

def _todo_add(a):
    if not a.strip(): return "Usage: todo add <text>"
    t = _load_todos()
    t.append({"text": a.strip(), "done": False})
    _save_todos(t)
    return f"Todo #{len(t)}: {a.strip()}"

def _todo_list():
    t = _load_todos()
    if not t: return "No todos"
    return "\n".join(f"[{'x' if x['done'] else ' '}] {i+1}. {x['text']}" for i, x in enumerate(t))

def _todo_done(a):
    try:
        i = int(a.strip()) - 1
        t = _load_todos()
        if 0 <= i < len(t):
            t[i]["done"] = True
            _save_todos(t)
            return f"Done: {t[i]['text']}"
        return "Invalid number"
    except: return "Usage: todo done <num>"

def _todo_remove(a):
    try:
        i = int(a.strip()) - 1
        t = _load_todos()
        if 0 <= i < len(t):
            x = t.pop(i)
            _save_todos(t)
            return f"Removed: {x['text']}"
        return "Invalid number"
    except: return "Usage: todo remove <num>"

def _note_add(a):
    if not a.strip(): return "Usage: note add <text>"
    n = _load_notes()
    n.append({"text": a.strip(), "ts": str(datetime.datetime.now())})
    _save_notes(n)
    return f"Note saved #{len(n)}"

def _note_list():
    n = _load_notes()
    if not n: return "No notes"
    return "\n".join(f"{i+1}. [{x['ts'][:10]}] {x['text']}" for i, x in enumerate(n))

reg(["todo add","add todo","new todo","todo new","add task","new task","add to do","make todo","todo it","create todo"], _todo_add, True)
reg(["todo list","todos","show todo","list todo","my todos","tasks","show tasks","list tasks","what todo","all todos"], _todo_list)
reg(["todo done","complete todo","finish todo","todo complete","done task","task done","mark done","mark complete","finish task","complete task"], _todo_done, True)
reg(["todo remove","delete todo","remove todo","drop todo","todo delete","todo del","remove task","delete task","drop task","kill todo"], _todo_remove, True)
reg(["note add","add note","new note","save note","note new","write note","make note","note it","note this","create note"], _note_add, True)
reg(["note list","notes","show notes","list notes","my notes","all notes","read notes","notes list","show all notes","view notes"], _note_list)

# ---------- FUN (8) ----------
reg(["dice","roll dice","roll d6","throw dice","dice roll","d6","roll a dice","dice throw","roll","roll die"], lambda a: f"Dice: {random.randint(1, int(a or 6))}", True)
reg(["coin","flip coin","toss","coin flip","toss coin","flip a coin","heads or tails","coin toss","flip","coin now"], lambda _: f"Coin: {random.choice(['Heads', 'Tails'])}")
reg(["random","random number","rand num","random int","rng","rand","pick random","roll num","random between","gen random"], lambda a: f"Random: {random.randint(int(a.split()[0]) if a else 1, int(a.split()[1]) if len(a.split()) > 1 else 100)}", True)
reg(["choose","pick","random choice","choose from","pick from","random pick","select","random select","choice of","pick one"], lambda a: f"Choice: {random.choice(a.split(','))}", True)
reg(["magic 8","magic ball","8 ball","magic eight","ask ball","predict","future","oracle","8ball","fate"], lambda _: f"🎱 {random.choice(['Yes','No','Maybe','Definitely','Absolutely not','Ask again','Unclear','Doubtful','Certainly'])}")
def _rps(a):
    u = (a.strip().lower() or "rock")
    c = random.choice(["rock", "paper", "scissors"])
    if u == c: return f"Tie! Both {u}"
    win = (u == "rock" and c == "scissors") or (u == "scissors" and c == "paper") or (u == "paper" and c == "rock")
    return f"You: {u} | CPU: {c} | {'You win!' if win else 'CPU wins'}"
reg(["rock paper scissors","rps","rock paper","rps game","play rps","rock-paper-scissors","rps battle","play rock","rock scissors","beat cpu"], _rps, True)
reg(["quote","random quote","give quote","inspire me","motivate me","quotes","quote of day","say quote","inspire","daily quote"], lambda _: random.choice(["Stay hungry, stay foolish. - Jobs","Imagination > knowledge. - Einstein","Be the change you wish to see. - Gandhi","Do or do not, there is no try. - Yoda","Code is poetry."]))
reg(["joke","tell joke","say joke","make me laugh","funny","joke please","jokes","crack joke","give joke","joke now"], lambda _: random.choice(["Computer ko bukhar kyun hua? Virus ho gaya!","Programmer ki biwi: 'Bazar chalo' | Programmer: 'Basar bhi to kar sakte'","Java aur JavaScript me farq? Chai aur coffee jaisa!"]))
reg(["hi","hello","hey","salam","assalam","yo","sup","greet","hello jarvis","hi jarvis"], lambda _: f"Hello {SETTINGS.get('owner', 'Sir')}! Ready.")

# ---------- APIs (10) ✅ FIX #5c: currency with try/except ----------
reg(["weather","weather in","weather of","weather at","weather now","current weather","weather report","weather today","weather check","what weather"], lambda a: urllib.request.urlopen(f"https://wttr.in/{urllib.parse.quote(a or 'Jhang')}?format=3", timeout=10).read().decode().strip(), True)
reg(["wiki","wikipedia","wiki search","wiki of","look up wiki","wiki lookup","who is","what is","wiki about","lookup wiki"], lambda a: json.loads(urllib.request.urlopen("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(a.replace(" ", "_")), timeout=10).read()).get("extract", "No info"), True)
reg(["news","latest news","headlines","news today","top news","news update","show news","news now","current news","get news"], lambda _: "Dawn News:\n" + "\n".join(re.findall(r'<title><!\[CDATA\[(.*?)\]\]></title>', urllib.request.urlopen("https://www.dawn.com/feeds/home", timeout=10).read().decode('utf-8', 'ignore'))[1:6]))

def _currency(a):
    try:
        p = a.split()
        if len(p) < 3: return "Usage: currency <amt> <from> <to>"
        amt = float(p[0]); frm = p[1].upper(); to = p[2].upper()
        d = json.loads(urllib.request.urlopen(f"https://api.exchangerate-api.com/v4/latest/{frm}", timeout=10).read())
        rate = d["rates"].get(to)
        if rate is None: return f"Currency {to} not found"
        return f"{amt} {frm} = {amt*rate:.2f} {to}"
    except Exception as e: return f"Currency error: {e}"
reg(["currency","convert currency","exchange rate","currency convert","forex","fx","money convert","currency rate","exchange money","convert money"], _currency, True)

def _define(a):
    try: return json.loads(urllib.request.urlopen(f"https://api.dictionaryapi.dev/api/v2/entries/en/{a}", timeout=10).read())[0]["meanings"][0]["definitions"][0]["definition"]
    except Exception as e: return f"Error: {e}"
reg(["define","dictionary","meaning of","define word","what means","word meaning","definition of","define this","definition","meaning"], _define, True)

def _dog():
    try:
        u = json.loads(urllib.request.urlopen("https://dog.ceo/api/breeds/image/random", timeout=10).read())["message"]
        webbrowser.open(u)
        return f"Opened: {u}"
    except Exception as e: return f"Error: {e}"
reg(["dog pic","dog photo","random dog","dog image","show dog","open dog","puppy pic","doggy pic","fetch dog","dog random"], _dog)

def _cat():
    try:
        u = json.loads(urllib.request.urlopen("https://api.thecatapi.com/v1/images/search", timeout=10).read())[0]["url"]
        webbrowser.open(u)
        return f"Opened: {u}"
    except Exception as e: return f"Error: {e}"
reg(["cat pic","cat photo","random cat","cat image","show cat","open cat","kitty pic","kitty","cat now","cat random"], _cat)

def _nasa():
    try:
        d = json.loads(urllib.request.urlopen("https://api.nasa.gov/planetary/apod?api_key=DEMO_KEY", timeout=10).read())
        return f"{d['title']}\n{d['explanation'][:300]}\n{d['url']}"
    except Exception as e: return f"Error: {e}"
reg(["nasa","nasa apod","space photo","astronomy pic","apod","space today","nasa image","daily space","cosmos","space daily"], _nasa)

def _country(a):
    try:
        d = json.loads(urllib.request.urlopen(f"https://restcountries.com/v3.1/name/{urllib.parse.quote(a)}", timeout=10).read())[0]
        return f"{d['name']['common']}\nCapital: {d.get('capital', ['?'])[0]}\nPopulation: {d.get('population', '?')}"
    except Exception as e: return f"Error: {e}"
reg(["country","country info","country info of","tell country","about country","country data","country details","country facts","country pop","country query"], _country, True)

def _ip_geo(a):
    try:
        d = json.loads(urllib.request.urlopen(f"http://ip-api.com/json/{a}", timeout=10).read())
        return f"IP: {d.get('query')}\nCountry: {d.get('country')}\nCity: {d.get('city')}\nISP: {d.get('isp')}"
    except Exception as e: return f"Error: {e}"
reg(["ip geo","ip location","locate ip","ip info","geo ip","where ip","ip country","ip city","ip whois","geo locate"], _ip_geo, True)

# ---------- APPS (8) ✅ FIX #4: screenshot returns path ----------
def _open_app(a):
    try: os.system(f"start {a}"); return f"Opened {a}"
    except Exception as e: return f"Error: {e}"
reg(["open app","launch app","start app","run app","open application","launch application","start application","run application","open program","launch program"], _open_app, True)

def _open_notepad(): os.system("start notepad"); return "Notepad opened"
def _open_calc(): os.system("start calc"); return "Calculator opened"
def _open_paint(): os.system("start mspaint"); return "Paint opened"
def _open_cmd(): os.system("start cmd"); return "CMD opened"

reg(["notepad","open notepad","launch notepad","run notepad","text editor","open text editor","editor","open editor","notepad now","start notepad"], _open_notepad)
reg(["calculator","calc app","open calculator","launch calculator","calc window","open calc","run calculator","calc open","calc now","calculator open"], _open_calc)
reg(["paint","open paint","launch paint","run paint","mspaint","paint app","open mspaint","start paint","paint now","ms paint"], _open_paint)
reg(["cmd","command prompt","open cmd","launch cmd","terminal","open terminal","shell","command line","start cmd","cmd open"], _open_cmd)

def _screenshot():
    if not HAS_PYAUTOGUI: return "pip install pyautogui"
    try:
        fn = f"shot_{datetime.datetime.now().strftime('%H%M%S')}.png"
        pyautogui.screenshot(fn)
        return f"Saved: {os.path.abspath(fn)}"
    except Exception as e: return f"Screenshot error: {e}"
reg(["screenshot","screen shot","capture screen","take screenshot","grab screen","screengrab","snap screen","capture","screen capture","snap"], _screenshot)

def _vol_up():
    if not HAS_PYAUTOGUI: return "pip install pyautogui"
    for _ in range(5): pyautogui.press('volumeup')
    return "Volume UP"
def _vol_down():
    if not HAS_PYAUTOGUI: return "pip install pyautogui"
    for _ in range(5): pyautogui.press('volumedown')
    return "Volume DOWN"
reg(["volume up","louder","sound up","increase volume","turn up","vol up","make louder","boost sound","volume increase","raise volume"], _vol_up)
reg(["volume down","quieter","sound down","decrease volume","turn down","vol down","make quieter","lower volume","reduce volume","down volume"], _vol_down)

# ---------- WEB (5) ----------
reg(["search","google","search for","look up","search web","google search","web search","google for","find on google","google it"], lambda a: (webbrowser.open("https://www.google.com/search?q=" + urllib.parse.quote(a)), f"Searching: {a}")[1], True)
reg(["youtube","yt","youtube search","search youtube","yt search","find video","play youtube","youtube for","find on youtube","video search"], lambda a: (webbrowser.open("https://www.youtube.com/results?search_query=" + urllib.parse.quote(a)), f"YouTube: {a}")[1], True)
reg(["open site","open website","goto","navigate to","go to site","open web","visit","open url","go","open page"], lambda a: (webbrowser.open(a if a.startswith("http") else "https://" + a), f"Opened: {a}")[1], True)
reg(["gmail","open gmail","launch gmail","mail","open mail","check mail","email","open email","goto gmail","open inbox"], lambda _: (webbrowser.open("https://mail.google.com"), "Gmail opened")[1])
reg(["whatsapp","open whatsapp","wa web","whatsapp web","launch whatsapp","open wa","wa open","goto whatsapp","visit whatsapp","open wa web"], lambda _: (webbrowser.open("https://web.whatsapp.com"), "WhatsApp opened")[1])

# ==================== COUNT & DISPATCH ====================
TOTAL = len(REGISTRY)
print(f"\n{'='*50}\n[JARVIS] TOTAL COMMANDS: {TOTAL}\n{'='*50}\n")

def do_work(cmd):
    if not cmd: return
    if cmd.lower() in ["exit","quit","bye","goodbye","stop"]:
        speak("Goodbye Sir"); return
    r = dispatch(cmd)
    if r: speak(str(r)); return
    speak(ask_groq(cmd))

# ==================== UI ====================
C_BG, C_CYAN, C_CYAN_DIM = "#020c12", "#00f0ff", "#007a99"
C_ORANGE, C_ORANGE_DIM, C_WHITE = "#ff6600", "#8a3300", "#e0ffff"

class JarvisHUD:
    def __init__(self, root):
        global HUD, LOG_BOX
        HUD = self
        self.root = root
        root.title(f"J.A.R.V.I.S. MK-2120  ·  {TOTAL} COMMANDS")
        root.geometry("1200x800"); root.configure(bg=C_BG); root.resizable(False, False)
        self.canvas = tk.Canvas(root, width=1200, height=800, bg=C_BG, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.a1 = 0; self.a2 = 0; self.pulse = 0
        self.draw_static(); self.widgets(); self.animate()

    def draw_static(self):
        c = self.canvas; cx, cy = 600, 400
        for i in range(0, 360, 15):
            a = math.radians(i)
            c.create_line(cx+250*math.cos(a), cy+250*math.sin(a), cx+400*math.cos(a), cy+400*math.sin(a), fill="#04202d", width=1)
        c.create_line(200,50,1000,50, fill=C_CYAN_DIM, width=2); c.create_line(200,750,1000,750, fill=C_CYAN_DIM, width=2)
        for (x1,y1,x2,y2) in [(50,300,200,300),(200,300,350,400),(50,500,200,500),(200,500,350,400),
                              (1150,300,1000,300),(1000,300,850,400),(1150,500,1000,500),(1000,500,850,400)]:
            c.create_line(x1,y1,x2,y2, fill=C_CYAN, width=2)
        for hx, hy in [(250,650),(950,650),(250,150),(950,150)]:
            pts = []
            for i in range(6):
                a = math.radians(i*60+30); pts.extend([hx+25*math.cos(a), hy+25*math.sin(a)])
            c.create_polygon(pts, outline=C_CYAN, fill="", width=2)
        c.create_text(600,30, text="J.A.R.V.I.S. / MK-2120 / MAINFRAME", fill=C_CYAN, font=("Consolas",14,"bold"))
        c.create_text(600,770, text=f"[ TOTAL COMMANDS: {TOTAL} ]", fill=C_ORANGE, font=("Consolas",12,"bold"))
        c.create_text(50,280, text="SIGNAL QUALITY", fill=C_WHITE, font=("Consolas",10,"bold"), anchor="w")
        c.create_text(50,295, text="STATUS: OPTIMAL", fill=C_CYAN, font=("Consolas",9), anchor="w")
        c.create_text(50,305, text=f"CMDS: {TOTAL}", fill=C_CYAN, font=("Consolas",9), anchor="w")
        c.create_text(1150,280, text="SYSTEM CORE 1", fill=C_WHITE, font=("Consolas",10,"bold"), anchor="e")
        c.create_text(1150,295, text="PWR: STABLE", fill=C_CYAN, font=("Consolas",9), anchor="e")
        c.create_text(1150,305, text="TEMP: 42C", fill=C_CYAN, font=("Consolas",9), anchor="e")
        c.create_text(600,340, text="TRACKING ACTIVE", fill=C_CYAN_DIM, font=("Consolas",9,"bold"))

    def widgets(self):
        tk.Button(self.root, text="⚙", command=self._settings, bg=C_BG, fg=C_CYAN, relief="flat",
                  font=("Arial",16,"bold"), activebackground=C_BG, activeforeground=C_ORANGE).place(x=1140,y=10)
        bf = tk.Frame(self.root, bg=C_BG); bf.place(x=30, y=700)
        self._btn(bf, "🎤 VOICE", "#ff00ff", voice_cmd).pack(side="left", padx=5)
        self._btn(bf, "👤 FACE", C_CYAN, lambda: threading.Thread(target=scan_face, daemon=True).start()).pack(side="left", padx=5)
        self._btn(bf, "✋ HAND", "#00ff88", lambda: threading.Thread(target=hand_ctrl, daemon=True).start()).pack(side="left", padx=5)
        global LOG_BOX
        LOG_BOX = scrolledtext.ScrolledText(self.root, width=55, height=6, bg="#01080d", fg=C_CYAN,
                                             font=("Consolas",9), borderwidth=0, highlightthickness=1, highlightbackground=C_CYAN_DIM)
        LOG_BOX.place(x=580, y=650)
        LOG_BOX.insert(tk.END, f"  SYSTEM BOOT OK · {TOTAL} Commands\n  Awaiting input, Sir.\n")
        self.entry = tk.Entry(self.root, width=50, bg="#01080d", fg=C_ORANGE, font=("Consolas",12),
                              insertbackground=C_ORANGE, relief="flat", highlightthickness=2,
                              highlightbackground=C_ORANGE_DIM, highlightcolor=C_ORANGE)
        self.entry.place(x=250, y=600)
        self.entry.bind("<Return>", lambda e: self._send())
        tk.Button(self.root, text="SEND ▸", command=self._send, bg="#01080d", fg=C_ORANGE,
                  relief="flat", font=("Consolas",10,"bold"), activebackground=C_ORANGE_DIM).place(x=640, y=598)
        self.status = tk.Label(self.root, text="● ONLINE", bg=C_BG, fg=C_CYAN, font=("Consolas",11,"bold"))
        self.status.place(x=30, y=20)

    def _btn(self, parent, text, color, cmd):
        return tk.Button(parent, text=text, command=cmd, bg="#01080d", fg=color, relief="flat",
                         font=("Consolas",9,"bold"), highlightthickness=1, highlightbackground=color, padx=10, pady=5)

    def update_status(self, text, color): self.status.config(text=f"● {text}", fg=color)

    def _send(self):
        c = self.entry.get().strip()
        if not c: return
        LOG_BOX.insert(tk.END, f"\nYOU: {c}\n"); LOG_BOX.see(tk.END); self.entry.delete(0, tk.END)
        threading.Thread(target=do_work, args=(c,), daemon=True).start()

    def animate(self):
        c = self.canvas; cx, cy = 600, 400; c.delete("anim")
        for i in range(12):
            a = math.radians((i*30) + self.a1)
            c.create_arc(cx-180, cy-180, cx+180, cy+180, start=math.degrees(a), extent=20,
                         style="arc", outline=C_ORANGE_DIM, width=3, tags="anim")
        c.create_oval(cx-130, cy-130, cx+130, cy+130, outline=C_CYAN, width=2, tags="anim")
        c.create_oval(cx-120, cy-120, cx+120, cy+120, outline=C_CYAN_DIM, width=1, tags="anim")
        for i in range(24):
            a = math.radians((i*15) - self.a2*1.5)
            c.create_line(cx+100*math.cos(a), cy+100*math.sin(a), cx+115*math.cos(a), cy+115*math.sin(a),
                          fill=C_CYAN, width=2, tags="anim")
        for i in range(6):
            a = math.radians((i*60) + self.a1*0.5)
            c.create_line(cx+60*math.cos(a), cy+60*math.sin(a), cx+80*math.cos(a), cy+80*math.sin(a),
                          fill=C_ORANGE, width=4, tags="anim")
            c.create_oval(cx+85*math.cos(a)-3, cy+85*math.sin(a)-3, cx+85*math.cos(a)+3, cy+85*math.sin(a)+3,
                          fill=C_ORANGE, outline="", tags="anim")
        pr = 40 + math.sin(math.radians(self.pulse))*5
        c.create_oval(cx-pr-10, cy-pr-10, cx+pr+10, cy+pr+10, fill=C_ORANGE_DIM, outline="", tags="anim")
        c.create_oval(cx-pr-5, cy-pr-5, cx+pr+5, cy+pr+5, fill=C_ORANGE, outline="", tags="anim")
        c.create_oval(cx-pr, cy-pr, cx+pr, cy+pr, fill=C_WHITE, outline="", tags="anim")
        c.create_line(cx-60, cy, cx+60, cy, fill=C_ORANGE, width=1, tags="anim")
        c.create_line(cx, cy-60, cx, cy+60, fill=C_ORANGE, width=1, tags="anim")
        self.a1 = (self.a1+1) % 360; self.a2 = (self.a2+2) % 360; self.pulse = (self.pulse+4) % 360
        self.root.after(40, self.animate)

    def _settings(self):
        w = tk.Toplevel(self.root); w.title("Settings"); w.geometry("400x350"); w.configure(bg=C_BG)
        tk.Label(w, text="J.A.R.V.I.S. CONFIG", bg=C_BG, fg=C_CYAN, font=("Consolas",12,"bold")).pack(pady=10)
        tk.Label(w, text="Groq API Key:", bg=C_BG, fg=C_WHITE).pack(anchor="w", padx=20)
        ke = tk.Entry(w, width=40, show="*", bg="#01080d", fg=C_ORANGE, relief="flat",
                      highlightthickness=1, highlightbackground=C_CYAN_DIM)
        ke.insert(0, SETTINGS.get("groq_api_key", "")); ke.pack(pady=5, padx=20)
        def save():
            SETTINGS["groq_api_key"] = ke.get().strip(); save_s(SETTINGS); w.destroy()
        tk.Button(w, text="SAVE", command=save, bg=C_CYAN, fg=C_BG, relief="flat",
                  font=("Consolas",10,"bold")).pack(pady=20)

if __name__ == "__main__":
    root = tk.Tk(); app = JarvisHUD(root)
    if not SETTINGS.get("groq_api_key"): root.after(500, app._settings)
    root.mainloop()
