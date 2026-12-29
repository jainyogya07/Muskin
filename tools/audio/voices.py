#!/usr/bin/env python
"""Dialogue for "2:15 AM" from Piper Hindi models (PROTOTYPE ONLY: non commercial licence, to be replaced by real actors).  python tools/audio/voices.py [ids...]
Every person = a mix of model weights + size of the throat (resampling) + pace + breath + place (intercom, phone, wall, porch)."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from ttsx import Voice
from scipy.linalg import solve_toeplitz
R, P, Y = "rohan", "pratham", "priyamvada"
#            model mix        size  pace  noise
WHO = dict(MUSKIN=({R: 1}, 1.0, 1.02, .72), MAA=({Y: 1}, .93, 1.10, .7), RADIO=({P: 1}, .96, 1.10, .5), OWNER=({P: .8, R: .2}, .90, 1.34, .45), AWAAZ=({Y: 1}, 1.05, 1.25, .5), MEHMAAN=({R: .55, P: .45}, .97, 1.22, .4),
           MUSKIN10=({Y: .8, R: .2}, 1.17, 1.02, .7), LADKA=({Y: .9, P: .1}, 1.25, 1.06, .7), CAROUSEL=({Y: .9, P: .1}, 1.06, 1.42, .35), MUSKIN30=({R: .9, P: .1}, .99, .98, .8), MUSKIN70=({R: .7, P: .3}, .90, 1.30, .6), BOODHA=({R: .7, P: .3}, .89, 1.42, .6),
           DADI=({Y: .85, P: .15}, .905, 1.46, .62), AAINA=({R: 1}, .985, 1.07, .55))
KIDS = [({Y: 1}, 1.22, 1.05, .6), ({Y: .85, P: .15}, 1.30, 1.0, .7), ({Y: .9, R: .1}, 1.14, 1.1, .6)]
FH = [({R: 1}, .86, 1.3, .5), ({P: 1}, .84, 1.35, .5), ({Y: 1}, .97, 1.3, .5), ({Y: .7, P: .3}, .92, 1.36, .5), ({R: .5, P: .5}, .95, 1.28, .5), ({Y: 1}, 1.22, 1.3, .6), ({R: .7, P: .3}, .80, 1.42, .5), ({Y: 1}, .88, 1.4, .5), ({P: .8, R: .2}, 1.0, 1.3, .5)]
T = {"s22_03": "यहाँ भी खिल गया तू?", "s22_04": "अच्छा। बाद में।", "s23_01": "छोटा सा स्वेटर बुन रही थी। नाप किसी ने बताया ही नहीं।", "s23_02": "आप... कौन?", "s23_03": "धागे के पीछे जा, बच्चे। जहाँ ख़त्म हो, वही मारना।", "s23_04": "और सुन। जाते वक़्त पीछे मत देखना।",
     "s23_05": "हिल मत। नाप ले रही हूँ।", "s23_06": "कहा था ना।", "s23_07": "ले। अब तू खोएगा नहीं।", "s24_01": "दस। तीस। सत्तर। ये सब... मैं हूँ?", "s24_02": "रुक। तू... लेट है।",
     "s25_01": "मैं तुझसे एक क़दम आगे हूँ। हमेशा।", "s25_02": "तू मुझसे आधा सेकंड पीछे था। मैंने देखा था।", "s25_03": "पहली बार तूने कुछ नया किया।", "s25_04": "फिर वही?", "s25_05": "ये मुक्का तो मेरा है।", "s25_06": "ये वही करता है जो मैं करता हूँ।", "s25_07": "और मार। और कुछ आता है तुझे?",
     "s28_01": "कितने लोग आए हैं यहाँ?", "s28_02": "एक छोटा सा सौदा करें, मेहमान?", "s28_03": "मिल गई।", "s28_04": "अंदर से बंद? मैं तो अंदर हूँ।",
     "s01_01": "...और अब रात के दो बज के पंद्रह मिनट हुए हैं। जो जाग रहे हैं, उनके लिए एक गाना। जो सो रहे हैं...", "s01_02": "वो सो ही रहें।", "s01_03": "दो पंद्रह? भाई, अभी तो बारह भी नहीं बजे।", "s01_04": "हाँ माँ, बस दो घंटे। बारिश बहुत है।", "s01_05": "सुन रहा है ना? बस साँस लेता रह।",
     "s01_06": "माँ, मैं गाड़ी चला रहा हूँ। साँस अपने आप आ रही है।", "s01_07": "हिम्मत मत हारना, बेटा। हम यहीं हैं।", "s01_08": "नहीं। नहीं नहीं नहीं।", "s01_09": "ठीक है। हाँ।", "s02_01": "कोई है? गाड़ी ख़राब हो गई है!", "s02_02": "मैं अंदर आ रहा हूँ! चोर नहीं हूँ। बस भीगा हुआ हूँ।", "s02_03": "पाँच सौ। एक रात का काफ़ी होना चाहिए।",
     "s03_01": "उठ।", "s04_01": "छह बजे इतना अँधेरा? सूरज ने भी छुट्टी ले ली।", "s04_02": "नमक। पूरा नमक। ये कल तक बिस्किट था।", "s05_01": "ओनर लोग घूमने गए हैं। और टिकट यहाँ भूल गए। रिच पीपल।", "s05_02": "मुस्कीन?", "s05_03": "मुस्कीन?", "s05_04": "नींद अच्छी आई?", "s05_05": "आप... ओनर हैं? सॉरी, मैं बिना पूछे रुक गया। पैसे प्लेट में रखे थे।",
     "s05_06": "भूख लगी होगी। किचन ऊपर है।", "s05_07": "हाँ, जी। वो ऊपर से कोई मेरा नाम ले रहा था।", "s05_08": "ऊपर तो कोई नहीं है।", "s06_01": "आप पहले जाइए।", "s10_01": "सपना था। सपना था। सप...", "s10_02": "मुझे बाहर जाना है। अभी।", "s10_03": "फ्रंट डोर अब नहीं खुलेगा। बारिश तेज़ है। आप भीग जाएँगे।", "s10_04": "भीगना चलेगा।",
     "s07_01": "उम्र सात, पहली साइकिल।", "s07_02": "उम्र उन्नीस, पहला प्यार।", "s07_03": "उम्र तीस, बेटी का जनम...", "s07_04": "ये तो मेरी लिखाई है।", "s07_05": "मेरी पहली साइकिल... कौन से रंग की थी?", "s07_06": "मुझे याद क्यों नहीं है?",
     "s08_01": "लिखाई मिट गई। अंदर की चीज़ देखनी पड़ेगी।", "s08_02": "उम्र ज़ीरो। ख़ाली है।", "s08_03": "तीनों? दो लोग, और एक इन्फ़ेंट। बच्चा कहाँ है?", "s09_01": "फ़्रिज बंद मत करना।",
     "s11_01": "जगह।", "s11_02": "खाली।", "s11_03": "है।", "s11_04": "श्श्श। वो आँख से नहीं, तस्वीर से देखता है।", "s11_05": "तीन हैं। एक जागता है तो दो सोते हैं। एक साथ कभी नहीं आते।", "s11_06": "और अगर आ गए तो?", "s13_01": "बैठ जाओ। बहुत थके हुए हो। बैठ जाओ।", "s13_02": "आप... पहले... आप बैठो!", "s13_03": "बैठ जाओ।", "s13_04": "कुर्सी खाली है।", "s13_05": "बस दो मिनट। फिर हमेशा।",
     "s14_01": "ऊपर मत जा।", "s14_02": "क्यों?", "s14_03": "क्योंकि तू जाएगा।", "s22_01": "कहाँ जा रहे हैं, मेहमान?", "s22_02": "आपका हॉलवे साफ़ करने।", "s26_01": "भैया, मेरी बॉल अंदर रह गई। निकाल दोगे?", "s26_02": "मेरी बेटी ने आज पहला क़दम रखा। देखोगे?", "s26_03": "रुक।", "s26_04": "तुम लोग असली नहीं हो।", "s26_05": "अभी नहीं हैं। मुझे तो जीने दे।",
     "s26_06": "जगह दो।", "s26_07": "तुम्हारा फ़्रेम तैयार है।", "s27_01": "सब झूठ था। दिल पे मत लीजिए।", "s27_02": "झूठ नहीं। अधूरा।",
     "s14b_01": "आइए। पाँच सौ रुपए। प्लेट में, सीधे करके।", "s14b_02": "आजकल कौन इतनी तमीज़ रखता है?", "s14b_03": "मुझे... बस जाना है। पैसे रख लीजिए।", "s14b_04": "मेहमान अपनी मर्ज़ी से आता है।", "s14b_05": "जाता मेरी मर्ज़ी से है।", "s14c_02": "वो मैं था। उस रात सीढ़ियों पे... वो मैं था।",
     "s15_01": "एक्स है। गाड़ी बाहर है। मैं चला।", "s15_02": "भूखे पेट, टूटी साँस के साथ? बैठ जाइए थोड़ी देर।", "s15_03": "आप हमेशा बैठने को क्यों कहते हैं?", "s15_04": "क्योंकि जो बैठ जाता है, वो फिर परेशान नहीं होता।",
     "s16_01": "हॉस्पिटल बैंड। इतना छोटा? नाम क्यों नहीं लिखा?", "s16_02": "छोड़! छोड़!", "s17_01": "भैया, धक्का दो ना।", "s17_02": "और ज़ोर से! वहाँ से जाओ। वहाँ रास्ता है।", "s17_03": "ये तो वही यार्ड है।", "s17_04": "दीवार बढ़ रही है। हो ही नहीं सकता।", "s17_05": "आओ बच्चों। आओ बच्चों। आओ, मुस्कीन।", "s17_06": "नहीं नहीं नहीं नहीं!",
     "s19_01": "गाना बंद। वो सुन रही है।", "s19_02": "मुस्कीन। खेलने का टाइम हो गया।", "s19_03": "मेरी साइकिल? ये तो खो गई थी।", "s20_01": "हो गया। हो गया, हो गया, हो गया।", "s20_02": "की। की ड्रॉअर में है।", "s20_03": "कहाँ चलें?", "s21_01": "बस। बस हो गया। मुझसे नहीं होगा।", "s21_02": "ठीक है। एक और बार।",
     "s02_10": "खुद खुल गया। ऑटोमैटिक होगा। अमीर लोग।", "s02_11": "बाप रे। ये घर है या होटल?", "s02_12": "बस दो मिनट। फिर उठ जाऊँगा।", "s02_13": "हाईवे दो बजे तक बंद है। जो जहाँ है, वहीं रहे।", "s02_14": "ये तो यही हॉलवे है। सीसीटीवी भी है। अच्छा है। सेफ़ है।", "s02_15": "इतना ही आता है। माँ ने सिखाया था।", "s02_16": "चाय गरम है। किसी ने अभी बनाई है।", "s02_17": "कल सुबह गाड़ी ठीक करवाऊँगा। फिर सीधा घर।", "s02_18": "पेंट अभी तक गीला है।", "s02_20": "मैंने तो नाम बताया ही नहीं।", "s02_19": "समझ गया। सोने का टाइम हो गया।", "s10_05": "किसी ने टीवी खुला छोड़ दिया है। बंद कर दीजिए। बिजली का बिल मेहमान भरते हैं।", "s10_06": "कल तक ये कमरा सुंदर था।", "s10_07": "रुको। ये तो... मैं हूँ।", "s10_08": "पीछे कुछ नहीं है। पीछे कुछ नहीं है।", "s10_09": "कुछ नहीं है।", "s10_10": "ख़तम। हो गया ख़तम।", "s10_11": "मुस्कीन।", "s10_12": "शुक्रिया। अब वो भी टीवी नहीं देखेगा।", "s26_10": "एक मिनट। बॉयलर वाले ने ग़लत दरवाज़ा खोल दिया।", "s26_11": "कौन सा बॉयलर?", "s26_12": "ठंड लग रही है।", "s26_13": "आग में खड़ा है। और ठंड लग रही है।", "s26_14": "लकड़ी दो।", "s26_15": "माफ़ कीजिए। आप अपनी लड़ाई जारी रखिए।", "s27_10": "आप बहुत अच्छे मेहमान हैं, मुस्कीन।", "s27_11": "इतने अच्छे, कि आपको जाने देना ग़लत होगा।", "s27_12": "मुस्कीन? अंदर आ जा।"}
LINES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/data/lines.json"))); _V = {}


def speak(text, who, seed=1, gap=.16, pace=1.0):
    """one person says it -> 44.1 kHz"""
    mixd, size, length, noise = who; k = json.dumps([mixd, seed]); v = _V.get(k) or _V.setdefault(k, Voice(mixd, seed)); v.reset(seed); out = []
    for y, al in v.say(text, length * size * pace, noise, .8): y = y / max(np.abs(y).max(), 1e-6); out += [y, np.zeros(int(22050 * gap))]
    y = np.concatenate(out); n = int(round(len(y) * 2 / size)); return np.asarray(sg.resample(np.r_[y, np.zeros(200)], int(n * (len(y) + 200) / len(y))))[:n]


def whisper(x, k=1.0, r=None, o=36):
    """voice -> whisper: the throat stays (LPC), the vocal cords become air"""
    r = r or rng("whisper"); n, h = 1024, 256; w = np.hanning(n + 1)[:n]; y = np.zeros(len(x) + n); x = np.r_[x, np.zeros(n)]; p = np.append(x[0], x[1:] - .9 * x[:-1])
    for i in range(0, len(x) - n, h):
        s = p[i:i + n] * w; c = np.correlate(s, s, "full")[n - 1:n + o]; e = c[0]
        if e < 1e-7: continue
        c[0] *= 1.0005; a = solve_toeplitz(c[:o], c[1:o + 1]); g = np.sqrt(max(c[0] - a @ c[1:o + 1], 1e-12) / n); z = sg.lfilter([g], np.r_[1, -a], r.standard_normal(n)); y[i:i + n] += z * w * .5
    y = y[:len(x) - n]; y = eq(y, [(80, -24), (250, -10), (700, -2), (2000, 2), (5000, 1), (12000, -4)]); return unit(y) if k >= 1 else unit(x[:len(y)]) * (1 - k) + unit(y) * k


def tone(x, *pts): return unit(eq(x, list(pts)))


def squash(x, amount=.5):                                                    # gentle voice compressor
    e = np.sqrt(np.convolve(x * x, np.hanning(1765) / np.hanning(1765).sum(), "same")) + 1e-4; return unit(x * (e / e.max()) ** (-amount) * (e > e.max() * .02) ** .3)


def keys(dur, r, n=2): return mix(*[(pool("keys", r)[0] if False else body("keys", r).hit(.12) if False else plate("brass", .05, .012, .002, r).hit(.05), r.uniform(0, dur), -8 - 6 * r.uniform()) for _ in range(n)], dur=dur + .4)


def make_line(id):
    l = LINES[id]; w = l["who"]; fx = l.get("fx", ""); t = T[id]; r = rng("voice", id); near, far, lev = 1.2, 30, -18
    if w == "FRAMEHEAD": x = mix(*[(unit(speak(t, p, 3 + i)), .02 + .10 * r.uniform(), -4 * r.uniform()) for i, p in enumerate(FH)]); x = mix((x, 0, 0), (whisper(x, 1, r), .01, -5)); x = through(unit(x), "window") ; x = tone(x, (80, 4), (300, 3), (1200, 2), (3000, 6), (8000, 2)); near, far, lev = 2.2, 40, -17
    elif w == "BHATTI":  # thirteen of them in one iron flue
        x = mix(*[(unit(speak(t, (p[0], p[1] * .84, p[2] * 1.12, p[3]), 23 + i)), .03 + .16 * r.uniform(), -5 * r.uniform()) for i, p in enumerate(FH)]); x = mix((sat(unit(x), 2.4), 0, 0), (whisper(x, 1, r), .02, -3)); ir = plate("iron", .5, .4, .01, r, (.3, .3), 14, 3500, 70); x = mix((x, 0, 0), (ir.ring(unit(x)), 0, -11), (noise(len(x) / SR, r, -3, 60, 900)[:len(x)], 0, -20)); x = tone(x, (70, 5), (250, 3), (900, 0), (2600, 5), (7000, -3)); near, far, lev = 2.4, 44, -16
    elif w == "BACHCHE": x = mix(*[(unit(whisper(speak(t, p, 11 + i), .72, r)), .015 + .05 * i, (-1, -5, -8)[i]) for i, p in enumerate(KIDS)]); x = tone(x, (80, -20), (250, -4), (900, 4), (2500, 0), (6000, -9), (12000, -20)); near, far, lev = 1.0, 9, -22
    else:
        p = WHO[w]; afraid = "whisper" in fx or id in ("s10_01", "s01_08"); x = speak(t, p, {"MUSKIN": 5, "MAA": 2, "OWNER": 7}.get(w, 4), .26 if w == "OWNER" else .13, .93 if afraid else 1.0); x = squash(x, .35)
        if "whisper" in fx: x = whisper(x, .82 if w == "MUSKIN" else 1.0, r); lev = -23
        if w == "MUSKIN": x = tone(x, (90, 0), (180, 2), (500, -1), (3000, 2), (8000, 1))
        if "shout" in fx: x = tone(sat(x, 2.2), (120, -5), (400, -1), (1500, 4), (3500, 5), (9000, 0)); x = inroom(x, "outside" if "porch" in fx else "hall", -13); lev = -15
        if "effort" in fx: x = tone(sat(x, 1.8), (150, -3), (1500, 3), (4000, 3))
        if "phone" in fx: x = speaker(x, "phone", r=r); g = np.ones(len(x)); [g.__setitem__(slice(a, a + N(r.uniform(.02, .07))), .08) for a in r.integers(0, len(x), 5 if "breaking" in fx else 2)]; x = x * np.convolve(g, np.ones(120) / 120, "same"); lev = -20
        if w == "RADIO": x = speaker(x, "radio", r=r); lev = -20
        if w == "LADKA": x = tone(mix((x, 0, 0), (whisper(x, 1, r), .01, -14)), (100, -12), (300, 0), (2500, 2), (8000, -3)); x = inroom(x, "outside", -12); near, far, lev = 2, 40, -21
        if w == "CAROUSEL":  # a fairground horn that has lain in the rain for thirty years: the tape sticks, the cone is torn
            n = len(x); dr = 1 + .035 * wander(n / SR + .01, r, 1.4)[:n] - .30 * np.clip(wander(n / SR + .01, r, 2.2)[:n] - .72, 0, 1) * 3; x = np.interp(np.clip(np.cumsum(dr), 0, n - 1), np.arange(n), x); y = unit(speak(t, ({P: 1}, .80, 1.42, .4), 9)); x = mix((unit(x), 0, 0), (y, .05, -11)); x = sat(speaker(unit(x), "radio", r=r), 3.0); g = np.ones(len(x))
            for a in r.integers(0, len(x), 6): g[a:a + N(r.uniform(.015, .05))] = .05
            x = unit(x * np.convolve(g, np.ones(90) / 90, "same")); x = tone(inroom(x, "outside", -5), (200, -12), (500, 0), (1500, 4), (3200, 2), (5000, -14)); near, far, lev = 7, 90, -16
        if w == "OWNER" and "close" in fx: x = tone(x, (90, 4), (200, 4), (900, 0), (3000, 2), (8000, 2)); near, far, lev = .8, 10, -15
        elif w == "OWNER" and "house" in fx:  # every wall of the house says it: all the intercoms, one after the other, and the cellar under them
            x = tone(x, (90, 3), (200, 3), (900, 0), (3000, 2)); y = tone(sat(unit(x), 1.6), (50, 10), (110, 8), (240, 2), (600, -14), (2000, -30))
            x = mix((unit(inroom(x, "stairs", -7)), .0, -3), (unit(speaker(x, "intercom", r=r)), .012, -7), (unit(speaker(x, "intercom", r=r)), .115, -11), (unit(inroom(speaker(x, "intercom", r=r), "hall", -5)), .235, -14), (y, .0, -6)); near, far, lev = 30, 120, -16
        elif w == "OWNER": x = speaker(tone(x, (90, 3), (200, 3), (900, 0), (3000, 2)), "intercom", r=r); near, far, lev = 1.4, 26, -18
        if w == "AWAAZ": x = inroom(tone(x, (100, -8), (400, 0), (2500, 1), (7000, -4)), "stairs", -6 if id == "s05_02" else -10); near, far, lev = 5, 60, -21
        if w == "MEHMAAN": x = tone(x, (90, 4), (200, 3), (800, -2), (2500, 3), (7000, -2)); near, far, lev = 1.4, 24, -18
        if w in ("MUSKIN70", "BOODHA"): x = x * (1 + .16 * np.sin(2 * np.pi * np.cumsum(5.6 + .8 * wander(len(x) / SR + .01, r, 2)[:len(x)]) / SR)); x = mix((x, 0, 0), (whisper(x, 1, r), 0, -13)); near, far = 1.6, 30
        if w == "DADI":  # eighty years of thread between the lips: thin, dry, very near, she is never in a hurry
            n = len(x); f0 = 5.1 + .9 * wander(n / SR + .01, r, 1.6)[:n]; x = x * (1 + .20 * np.sin(2 * np.pi * np.cumsum(f0) / SR)); d = 1 + .006 * np.sin(2 * np.pi * np.cumsum(f0) / SR + .7); x = np.interp(np.clip(np.cumsum(d), 0, n - 1), np.arange(n), x); x = mix((unit(x), 0, 0), (whisper(x, 1, r), .004, -9)); x = tone(x, (110, -8), (260, 1), (700, 2), (1700, 3), (3600, 1), (7000, -5)); near, far, lev = (.8, 9, -17) if "close" in fx else (2.0, 26, -19)
        if w == "AAINA":  # his own voice from behind glass: a hair late with itself, the pane sings along
            n = len(x); y = np.interp(np.clip(np.arange(n) * .985, 0, n - 1), np.arange(n), x); ir = plate("glass", .55, .5, .006, r, (.3, .4), 16, 9000, 420); x = mix((unit(x), 0, 0), (unit(y), .017, -4), (ir.ring(unit(x)), .004, -15), (whisper(x, 1, r), .03, -15)); x = tone(x, (110, -5), (300, -1), (1200, 1), (3200, 4), (8000, 2)); near, far, lev = 1.4, 26, -17
        if w in ("MUSKIN10", "MUSKIN30"): near, far = 1.6, 30
    x = fade(np.r_[np.zeros(N(.05)), unit(x), np.zeros(N(.10))], .004, .03); h = N(.04); e = np.array([np.sqrt(np.mean(q ** 2)) for q in np.array_split(x, max(1, len(x) // h))]); q9 = np.clip(e / max(np.percentile(e, 95), 1e-6) * 9, 0, 9).round().astype(int)
    save(id, x, level=lev, near=near, far=far, cat="voice", kbps=56, cut=False, hot=4.0, d=round(len(x) / SR, 2), m="".join(map(str, q9)))


def extras():
    r = rng("extra"); M = WHO["MUSKIN"]
    for i, (n, t) in enumerate((("kids_giggle", "ही ही ही ही!"), ("kids_giggle_b", "हा हा हा!"))): x = mix(*[(unit(speak(t, p, 21 + i + j, pace=.7)), .05 * j, -3 * j) for j, p in enumerate(KIDS)]); save(n, inroom(tone(x, (100, -20), (400, 0), (3000, 0), (9000, -10)), "corridor", -8), level=-24, near=1.5, far=26, cat="voice", kbps=56)
    ef = [speak(t, ({R: 1}, .98, .75, .8), 31 + i) for i, t in enumerate(("हह!", "अह!", "हफ़!", "अघ!"))]; save("mu_effort", [tone(mix((sat(unit(x), 2), 0, 0), (breath(.4, r, "out", .9, 1), .02, -6)), (150, -4), (1500, 3), (4000, 2)) for x in ef], level=-22, near=1, far=8, cat="body")
    hu = [speak(t, ({R: 1}, 1.03, .85, .9), 41 + i) for i, t in enumerate(("आह!", "आघ!", "उह!"))]; save("mu_hurt", [tone(mix((sat(unit(x), 2.6), 0, 0), (breath(.5, r, "in", 1, 1, .4), len(x) / SR * .7, -5)), (150, -3), (1500, 4), (4000, 3)) for x in hu], level=-18, near=1, far=8, cat="body")
    ws = [speak(t, p, 50 + i, pace=.9) for i, (t, p) in enumerate((("जगह ख़ाली है।", a) for a in FH + KIDS))]; L = [(unit(whisper(x, 1, r)), r.uniform(0, 12), -10 * r.uniform()) for x in ws for _ in range(4)]; save("crowd_whisper", loopable(fit(through(mix(*L, dur=14.4), "window"), N(14.4))), level=-31, near=2, far=16, cat="sfx", loop=True, kbps=64)
    save("name_whisper", [inroom(unit(whisper(speak("मुस्कीन।", p, 60 + i, pace=1.15), 1, r)), "hall", -9) for i, p in enumerate((FH[2], FH[6], KIDS[0]))], level=-27, near=1.5, far=20, cat="sfx")
    save("woman_cry", loopable(fit(through(inroom(mix(*[(unit(speak("हू... हू हू... ", ({Y: 1}, .97, 1.5, .8), 70 + i, pace=1.1)) * .8, .4 + i * 2.5, -3 * r.uniform()) for i in range(5)], dur=12.4), "stairs", -2), "door"), N(12.4))), level=-38, near=6, far=50, cat="sfx", loop=True, kbps=56)


if __name__ == "__main__":
    family("voices"); want = sys.argv[1:]
    for id in [k for k, l in LINES.items() if not l.get("silent") and (not want or k in want)]: make_line(id)
    if not want or "extras" in want: extras()
