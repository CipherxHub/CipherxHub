"""Every word on the profile lives here. Edit this file, then run: python build/build.py text

In text, *stars* make words bold and coloured. App names and store links are in app_list.py."""

GH = "https://github.com/CipherxHub/"

# Ice headings: key -> words. Keep them under about 24 characters.
HEADINGS = {
    "summit": "CHOOSE A SUMMIT",
    "apps": "SIX APPS, BUILT WITH AI",
    "patches": "PATCHES I'VE EARNED",
    "camp": "AT BASE CAMP",
    "security": "CYBER SECURITY",
    "devops": "DEVOPS",
    "ml": "AI / MACHINE LEARNING",
    "genai": "GENERATIVE AI",
    "android": "ANDROID APPS",
    "trail": "THE CLIMB SO FAR",
    "cipher": "CRACK THE CIPHER",
    "projects": "PROJECTS",
    "tools": "TOOLS",
    "credentials": "CREDENTIALS",
    "writing": "WRITING",
    "proof": "CREDENTIALS & WRITING",
}

# Project tickets on the README, in order. `icon` art comes from build/icons.py (patch-<key>.svg).
# link: a full URL, or a page such as "tracks/devops.md" for private work.
PROJECTS = [
    dict(key="usbkey-guard", title="usbkey-guard", stamp="ON PYPI", color="#8E1B29", light="#FF9C8F",
         link="https://github.com/CipherxHub/usbkey-guard",
         text="Keeps your Windows files encrypted until you plug in the right USB stick."),
    dict(key="portal-mcp", title="student-portal-mcp", stamp="35 TOOLS", color="#48209A", light="#CBB2FF",
         link="https://github.com/CipherxHub/student-portal-mcp",
         text="Lets an AI assistant tell you how many classes you can skip. Only 2 tools can change anything."),
    dict(key="captchx", title="CaptchX", stamp="20 MS", color="#B47D00", light="#FFD45C",
         link="https://github.com/CipherxHub/CaptchX",
         text="Reads simple text captchas with a tiny model that runs entirely inside your browser."),
    dict(key="vpn", title="ikev2-vpn", stamp="1 SCRIPT", color="#0C6E7E", light="#7FE3EC",
         link="https://github.com/CipherxHub/cipherxhub-ikev2-vpn",
         text="Turns a bare Linux server into a VPN. 22 manual steps became one script."),
    dict(key="road-study", title="uav-road-damage-study", stamp="RESEARCH", color="#1F6A45", light="#8FE8B4",
         link="tracks/machine-learning.md",
         text="Teaching drones to spot *cracks and potholes.* A research project on training better detectors from aerial images."),
    dict(key="secureface", title="SecureFace Unlock", stamp="PRIVATE", color="#173E9A", light="#9DBBFF",
         link="tracks/cyber-security.md",
         text="Opens Windows with your face and refuses a photo of it."),
]

# App tickets on tracks/android.md. Keys must match app_list.py, which holds the names.
APP_TICKETS = [
    dict(key="fitkatori", stamp="OFFLINE", color="#1C5B36", light="#A6EFB0",
         text="A calorie tracker made for Indian food. Type \"2 roti, 1 katori dal\" and it does the maths. Tracks *15 nutrients,* plans seven days of meals, and logs by typing, speaking or barcode."),
    dict(key="flipnook", stamp="FLIP FLOP", color="#A9560B", light="#FFC77D",
         text="A flip clock, timer and stopwatch that doubles as a screensaver. *Every flip is a custom animation,* built in Kotlin and Jetpack Compose without a clock library."),
    dict(key="campus", stamp="CLIENT APP", color="#0E5A4E", light="#7DF0C8",
         text="College life in one app: attendance, timetable, marks, exams, fees and leave. It is just a client, so *your data goes straight to the portal,* never through a server of mine. Team project."),
    dict(key="clackdeck", stamp="ONE PRESS", color="#4A5164", light="#FFD45C",
         text="Turns your phone into a deck of *big keys.* One press starts a timer, plays a song or turns on the torch."),
    dict(key="lapdeck", stamp="FREE", color="#1D47B8", light="#A9C4FF",
         text="The same idea for your laptop. Connects as a *Bluetooth keyboard and mouse,* so there's nothing to install on Windows, macOS or Linux."),
    dict(key="repairs", stamp="NO BACKEND", color="#16296E", light="#9DBBFF",
         text="Report a broken fan or a security issue in a few taps. It is just a client that *turns a web portal into native screens,* with encrypted sign-in and no ads or analytics."),
]

# Handwritten notes on taped paper: key -> text and colours.
NOTES = {
    "apps": dict(color="#143F38", light="#7DF0C8", tape="#FFC21A",
        text="I had the ideas and *AI wrote the code.* The two student apps are just clients, so *your data goes straight to the portal.* Tap a patch to meet the app."),
    "camp": dict(color="#4A1F5E", light="#FFC9F0", tape="#5FD3DD",
        text="I write about security for *WitWaves,* lead technical teams in two *student clubs*, and I'm *open to internships and freelance work.*"),
    "cipher": dict(color="#0E2A33", light="#7DF0C8", tape="#D7263D",
        text="Base camp picked up this radio message. Decode it and *email me the secret word.* The key is hidden on this page."),
    "android": dict(color="#143F38", light="#7DF0C8", tape="#FFC21A",
        text="I had the ideas and *AI wrote the code.* The source is private, so *message me* if you'd like a demo."),
    "security": dict(color="#5A1420", light="#FFB3A3", tape="#FFC21A",
        text="I build *defensive tools* and study how attacks work so I can explain and prevent them."),
    "devops": dict(color="#0B4A5C", light="#FFD45C", tape="#FFC21A",
        text="I automate the path from *a commit* to something people can *install or connect to.*"),
    "tools-devops": dict(color="#0B4A5C", light="#FFD45C", tape="#5FD3DD",
        text="Linux, Bash, PowerShell, Docker, GitHub Actions, strongSwan, UFW, Vercel, Cloudflare Workers"),
    "ml": dict(color="#5C3A08", light="#FFD45C", tape="#FFC21A",
        text="I work on *computer vision,* from training and evaluation to running models on a user's own device."),
    "tools-ml": dict(color="#5C3A08", light="#FFD45C", tape="#5FD3DD",
        text="Python, YOLO, ONNX Runtime, WebAssembly, NumPy, pandas, Matplotlib, Jupyter"),
    "genai": dict(color="#42186E", light="#FF9BD2", tape="#FFC21A",
        text="I connect *language models to real systems* and put limits on what they can change."),
    "tools-genai": dict(color="#42186E", light="#FF9BD2", tape="#5FD3DD",
        text="Model Context Protocol, TypeScript, Node.js, Python, Ollama, n8n, Docker"),
}

# Certificate plaques. `full` is the complete name, used as alt text.
CERTS = [
    dict(key="educator", title="Cybersecurity Educator", issuer="Red Team Leaders, 2025",
         full="Certified Cybersecurity Educator Professional, Red Team Leaders, 2025",
         link="https://courses.redteamleaders.com/exam-completion/e18363d585499bb6"),
    dict(key="google", title="Google IT Support", issuer="Google and Coursera, 2026",
         full="Google IT Support Specialization, 2026",
         link="https://www.coursera.org/account/accomplishments/specialization/GIP6ZS7FV06U"),
    dict(key="iot", title="Industrial IoT Security", issuer="CU Boulder, 2026",
         full="Industrial IoT Markets and Security, University of Colorado Boulder, 2026",
         link="https://www.coursera.org/account/accomplishments/verify/MXJ9F12132SY"),
]

# The trail map, oldest first. It has exactly 8 places; to add one, remove the least important.
TRAIL = [
    ("Oct 2024", "AES-Tools", "file encryption"),
    ("Mar 2025", "Dns-Analyser", "spotting DNS tunnels"),
    ("Mar 2026", "StealthWisp", "Wi-Fi auditing"),
    ("May 2026", "ikev2-vpn", "one-script VPN"),
    ("Sep 2026", "Road damage", "cracks seen by drone"),
    ("Oct 2026", "Portal assistant", "AI meets student life"),
    ("Nov 2026", "usbkey-guard", "live on PyPI"),
    ("Dec 2026", "CaptchX", "a model in the browser"),
]

# The body of each field page. Special lines: [[ticket <project key>]], [[apps]] and [[tools]].
# "## Projects", "## Tools", "## Credentials", "## Writing" and "## Credentials and writing" become ice headings.
# Keep the {GH} links and tables as they are: this part stays real text, so people can copy and search it.
FIELDS = {
"cyber-security": f"""## Projects

[[ticket usbkey-guard]]

- Encrypts with AES-GCM, so an administrator without the USB key and passphrase can't read the files
- Locks folders again when the stick is pulled out
- Documents its own [limitations]({GH}usbkey-guard/blob/HEAD/LIMITATIONS.md)
- Install with `pip install usbkey-guard`

[[ticket secureface]]

Team project.

- Rejects photos with an anti-spoofing model and a vote across several frames
- Built as a native Windows Credential Provider
- Protects enrolled face templates with Windows DPAPI
- Has a written threat model, plus tests for tampering, replay and fuzzing

### Network and password security
- [**Dns-Analyser**]({GH}Dns-Analyser): captures DNS traffic and scores domain entropy to spot possible tunnelling
- [**StealthWisp**]({GH}StealthWisp): audits Wi-Fi security on Windows
- [**firewall**]({GH}firewall): rule-based packet filtering for Linux, with logging and rate limiting
- [**passcrack**]({GH}passcrack): teaches hashing, salting and cracking techniques
- [**SecurePass-Pro**](https://cipherxhub.github.io/SecurePass-Pro/): checks password strength in the browser

## Credentials and writing
- [Certified Cybersecurity Educator Professional](https://courses.redteamleaders.com/exam-completion/e18363d585499bb6), Red Team Leaders, 2025
- [Industrial IoT Markets and Security](https://www.coursera.org/account/accomplishments/verify/MXJ9F12132SY), University of Colorado Boulder, 2026
- [StealthWisp: The Ghost WiFi Auditor for Windows](https://www.witwaves.in/posts/stealthwisp-the-ghost-wifi-auditor-for-windows), WitWaves
""",
"devops": f"""## Projects

[[ticket vpn]]

- Automates 22 manual steps, including certificates, strongSwan and firewall rules
- Creates the certificate authority and server certificates with 4096-bit RSA keys
- Sets up as many as 10 users during installation
- Comes with a [manual guide]({GH}cipherxhub-ikev2-vpn/blob/HEAD/manual-steps.md) that explains each step

[[ticket portal-mcp]]

Team project.

- Runs its test suite in GitHub Actions
- Ships with a Dockerfile

[[ticket usbkey-guard]]

- Published [on PyPI](https://pypi.org/project/usbkey-guard), so anyone can install it with one command
- Has [workflows]({GH}usbkey-guard/tree/HEAD/.github/workflows) for testing on two Python versions and for building releases

## Tools
[[tools]]

## Credentials
- [Google IT Support Specialization](https://www.coursera.org/account/accomplishments/specialization/GIP6ZS7FV06U), 2026
""",
"machine-learning": f"""## Projects

[[ticket road-study]]

A research project on finding road damage in drone images, so roads can be inspected faster and more safely. It looks at how to train a detector well when some kinds of damage are rare.

Work in progress. More details will follow when it's published.

[[ticket captchx]]

- **Model:** CRNN with CTC decoding, reduced to int8 and 4 MB compressed
- **Speed:** about 20 ms per read in WebAssembly

[[ticket secureface]]

Team project.

Face login for Windows that chains three models: YuNet for detection, SFace for recognition and MiniFASNet for anti-spoofing.

## Tools
[[tools]]
""",
"generative-ai": f"""## Projects

[[ticket portal-mcp]]

Team project.

An unofficial Model Context Protocol server that lets an AI assistant answer questions about a student account.

> **"How many more classes can I skip and still hold 75%?"**

- Offers 35 tools, covering attendance, marks, timetables, exams and hostel leave
- Keeps 33 of those tools read-only
- Protects the other two with a preview, a single-use token and a matching confirmation
- Works with Claude, Cursor, OpenCode and other MCP clients

[[apps]]

From a calorie tracker to a Bluetooth control deck for laptops. I had the ideas and AI wrote the code.

## Writing
- [How to run Qwen 3.5 (2B) locally with Ollama](https://www.witwaves.in/posts/unleash-the-beast-how-to-run-qwen-35-abliterated-2b-locally-with-ollama), WitWaves
- [Flexible AI workflow automation with n8n](https://www.witwaves.in/posts/flexible-ai-workflow-automation-n8n), WitWaves

## Tools
[[tools]]
""",
}
