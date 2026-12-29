import os, re, glob
PROXY_HOST = "PROXY_HOST"
host_hits = auth_hits = login_hits = 0
for f in glob.glob("src/smali*/**/*.smali", recursive=True):
    s = open(f, encoding="utf-8", errors="ignore").read(); o = s
    for a, b in [("https://api.deepseek.com", "https://" + PROXY_HOST),
                 ("https://chat.deepseek.com", "https://" + PROXY_HOST),
                 ("api.deepseek.com", PROXY_HOST), ("chat.deepseek.com", PROXY_HOST)]:
        s = s.replace(a, b)
    if s != o: open(f,"w",encoding="utf-8").write(s); host_hits += 1
    s = open(f, encoding="utf-8", errors="ignore").read(); o = s
    s = re.sub(r'(const-string\s+[vp]\d+,\s+)"Bearer [^"]*"', r'\1"Bearer proxy"', s)
    if s != o: open(f,"w",encoding="utf-8").write(s); auth_hits += 1
    s = open(f, encoding="utf-8", errors="ignore").read(); o = s
    for name in ("isLoggedIn","isAuthenticated","hasAccount","isSignedIn"):
        pat = re.compile(r'(\.method\s+public\s+' + name + r'\(\)Z\s*\n)(.*?)(\.end method)', re.S)
        s = pat.sub(lambda m: m.group(1) + "    .locals 1\n    const/4 v0, 0x1\n    return v0\n" + m.group(3), s)
    if s != o: open(f,"w",encoding="utf-8").write(s); login_hits += 1
print("host=%d auth=%d login=%d" % (host_hits, auth_hits, login_hits))
os.makedirs("src/res/xml", exist_ok=True)
open("src/res/xml/network_security_config.xml","w").write('<?xml version="1.0" encoding="utf-8"?><network-security-config><base-config cleartextTrafficPermitted="true"><trust-anchors><certificates src="system"/><certificates src="user"/></trust-anchors></base-config></network-security-config>')
p = "src/AndroidManifest.xml"; m = open(p, encoding="utf-8", errors="ignore").read()
if "networkSecurityConfig" not in m:
    m = m.replace("<application", '<application android:networkSecurityConfig="@xml/network_security_config" android:usesCleartextTraffic="true"', 1)
    open(p,"w",encoding="utf-8").write(m)
