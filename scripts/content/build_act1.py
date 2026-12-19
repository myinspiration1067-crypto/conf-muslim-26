"""One-off builder for content/act1.json from the content team's draft doc (2026-12-19) + Alya/pan's map layout.
After this the JSON is the source of truth; edit it directly."""
import json
P = "content/act1.json"
old = json.load(open(P, encoding="utf-8"))

def L(*rows, w=16):
    assert all(len(r) == w for r in rows), [len(r) for r in rows]; return list(rows)
def say(*lines, who=None):
    d = {"say": list(lines)}
    if who: d["who"] = who
    return d
def clue(cid, *lines, who=None):
    return [{"if": f"star:{cid}", "then": [say(*lines, who=who)], "else": [say(*lines, who=who), {"star": cid}, say("(Clue noted ★)", who="player")]}]
def prop(x, y, art, talk=None, name="", **kw):
    d = {"x": x, "y": y, "art": art, **kw}
    if talk: d["talk"] = talk; d["name"] = name
    return d

maps = {}
# ---------- interiors ----------
maps["bilik"] = {"name": "Bilik Adi", "background": "#1a1410",
  "layout": L("WWWwWWWwWW", "W,,,,,,,,W", "W,,,,,,,,W", "W,,,,,,,,W", "W,,,,,,,,W", "W,,,,,,,,W", "WWWW,,WWWW", w=10),
  "exits": [{"x": 4, "y": 6, "w": 2, "h": 1, "to": "ara", "at": [3, 6]}],
  "props": [prop(1, 1, "bed", h=2, talk=[say("(Five more minutes...)", who="player"), say("(No. Mak is already angry.)", who="player")], name="Katil"),
            prop(7, 1, "table", talk=[{"if": "nasi", "then": [say("(I already took the nasi lemak.)", who="player")], "else": [say("(Empty table.)", who="player")]}], name="Meja"),
            prop(3, 4, "rug", w=2, solid=False)],
  "npcs": [{"id": "mother", "name": "Mak", "sprite": "mother", "x": 6, "y": 3, "mark": "!nasi",
            "talk": [{"if": "nasi", "then": [say("Go on, Adi. Uncle Sharvin's stall is on Jalan Ayam Pilah. Down the road, then left.")],
                      "else": [say("Here. Two bungkus of nasi lemak for Uncle Sharvin's stall.", "Straight there, okay? No playing first."), {"set": "nasi"}, say("(Got: Nasi lemak ×2)", who="player")]}]}]}

maps["masjid"] = old["maps"]["masjid"]
maps["masjid"]["exits"][0].update(to="masjid_luar", at=[7, 6])
maps["masjid"]["npcs"] = [{"id": "ustaz", "name": "Ustaz Airil", "sprite": "ustaz", "x": 7, "y": 1, "mark": "allStars",
  "talk": [{"if": "boss", "then": [say("Go on, Adi. Make things right with Hafiz.")],
    "else": [{"if": "allStars",
      "then": [{"shake": 250}, {"cinematic": "ustaz_scold", "fx": "shake", "say": ["Adi! I taught you this in class.", "Were you listening, or sleeping? LET ME QUIZ YOU!"]},
               {"minigame": "boss"}, {"set": "boss"},
               {"cinematic": "ustaz_calm", "say": ["Alhamdulillah, you remembered!", "Now do the hard part. Go and make things right with Hafiz."]}],
      "else": [say("Eh, Adi! You haven't seen the whole kampung yet. Go and look around.")]}]}]}]
maps["masjid"]["events"] = [{"id": "enter", "x": 1, "y": 6, "w": 12, "h": 1, "script": [{"emote": "ustaz", "icon": "!"}, say("Assalamualaikum, Adi.", who="ustaz")]}]

# ---------- outside: 2 x 3 grid, horizontal links on row 6, vertical links on column 8 ----------
maps["kebun"] = {"name": "Kebun", "edges": {"right": "masjid_luar", "down": "ara"},
  "layout": L("################", "#..f...........#", "#..............#", "#.........f....#", "#..............#", "#.......=......#", "#===============", "#.......=...f..#", "########=#######"),
  "buildings": [{"x": 2, "y": 1, "w": 3, "h": 2, "art": "wakaf"}],
  "props": [prop(5, 2, "board2", talk=clue("wakaf", "SURAH AL-HUJURAT, VERSE 12", "Allah tells us not to do ghibah. It is compared to eating the flesh of your dead brother."), name="Papan tanda wakaf"),
            prop(10, 1, "banana", h=2, talk=[say("(The bananas aren't ripe yet.)", who="player")], name="Pokok pisang"),
            prop(12, 1, "coconut", h=2, talk=[say("(Too high to climb. Mak would kill me.)", who="player")], name="Pokok kelapa"),
            prop(14, 3, "coconut", h=2),
            prop(11, 4, "chicken", talk=[say("Petok! Petok!")], name="Ayam"),
            prop(13, 7, "chicken", talk=[say("Petok...?")], name="Ayam"),
            prop(1, 4, "fence"), prop(2, 4, "fence"), prop(5, 4, "fence"), prop(6, 4, "fence")],
  "npcs": [{"id": "elder", "name": "Tok Wan", "sprite": "elder", "x": 3, "y": 3,
            "talk": [say("Assalamualaikum, Adi. Sit, sit. If you have a question about what you've learnt today, ask Tok Wan."), {"ask": True}]}]}

maps["masjid_luar"] = {"name": "Masjid", "edges": {"left": "kebun", "down": "simpang"},
  "layout": L("################", "#..............#", "#..............#", "#..............#", "#..............#", "#......==......#", "===============#", "#.......=......#", "########=#######"),
  "buildings": [{"x": 5, "y": 1, "w": 6, "h": 4, "art": "masjid", "door": {"x": 7, "y": 5, "w": 2, "to": "masjid", "at": [6, 8]}}],
  "props": [prop(11, 4, "board", talk=clue("surau", "JAGA LIDAH (GUARD YOUR TONGUE)", "Ghibah: saying something about a person that they would dislike, even if it's true.", "Fitnah: saying something about them that is not true.", "(Sahih Muslim 2589)"), name="Papan notis surau"),
            prop(3, 3, "lamp", h=2), prop(13, 3, "lamp", h=2),
            prop(12, 2, "bench", talk=[say("(A bench for the uncles after Subuh.)", who="player")], name="Bangku"),
            prop(2, 7, "bike", talk=[say("(Someone's bike. Not Hafiz's, no basket.)", who="player")], name="Basikal")]}

maps["ara"] = {"name": "Jalan Ara Berjaya", "edges": {"up": "kebun", "right": "simpang", "down": "ayam"},
  "layout": L("########=#######", "#.......=......#", "#.......=......#", "#.......=......#", "#.......=......#", "#..==...=..==..#", "#===============", "#.......=......#", "########=#######"),
  "buildings": [{"x": 1, "y": 1, "w": 6, "h": 4, "art": "house", "door": {"x": 3, "y": 5, "w": 2, "to": "bilik", "at": [4, 5]}},
                {"x": 9, "y": 1, "w": 6, "h": 4, "art": "house2"}],
  "props": [prop(1, 7, "clothesline", w=2, talk=[say("(Mak's laundry. Better not touch it.)", who="player")], name="Ampaian"),
            prop(6, 5, "mailbox", talk=[say("(No letters today.)", who="player")], name="Peti surat"),
            prop(5, 7, "cat", talk=[say("Meow."), say("(The cat stretches in the sun.)", who="player")], name="Kucing"),
            prop(14, 7, "motor", talk=[say("(Nana's abah's motorbike.)", who="player")], name="Motosikal")],
  "npcs": [{"id": "nana", "name": "Nana", "sprite": "nana", "x": 13, "y": 5, "mark": "!star:duel",
            "talk": [{"if": "star:duel", "then": [say("Rematch later! Go, your nasi lemak is getting cold.")],
                      "else": [say("Adi! You're finally awake.", "I challenge you to a DUEL! Answer my questions!"), {"minigame": "duel"}, {"star": "duel"},
                               say("Hmph. Not bad. Everyone's talking about Hafiz today, you know. Look around the kampung.")]}]}]}

maps["simpang"] = {"name": "Simpang", "edges": {"up": "masjid_luar", "left": "ara", "down": "padang"},
  "layout": L("########=#######", "#.......=..~~~.#", "#.......=..~~~.#", "#.f.....=......#", "#.......=......#", "#.......=......#", "=========......#", "#.......=...f..#", "########=#######"),
  "props": [prop(9, 5, "sign", talk=[say("↑ Masjid     ← Jalan Ara Berjaya     ↓ Padang & Sekolah")], name="Papan tanda"),
            prop(3, 1, "coconut", h=2), prop(5, 4, "banana", h=2), prop(13, 5, "coconut", h=2),
            prop(11, 4, "cat", talk=[say("(A cat staring at the fish in the pond.)", who="player")], name="Kucing"),
            prop(2, 7, "bench", talk=[say("(Nobody's here. Everyone is at the warung.)", who="player")], name="Bangku")]}

maps["ayam"] = {"name": "Jalan Ayam Pilah", "edges": {"up": "ara", "right": "padang"},
  "layout": L("########=#######", "#.......=......#", "#.......=......#", "#.......=......#", "#.......=......#", "#.......=......#", "#===============", "#.......=...f..#", "################"),
  "buildings": [{"x": 2, "y": 2, "w": 3, "h": 2, "art": "warung"}, {"x": 10, "y": 1, "w": 4, "h": 3, "art": "kedai"}],
  "props": [prop(14, 4, "board2", talk=clue("kedai", "SEMBANG BOLEH, MENGUMPAT JANGAN!", "\"I didn't say his name\" is not an excuse. If people know who you mean, it can still hurt him."), name="Papan Kedai Pak Mat"),
            prop(6, 4, "bike", talk=clue("bike", "(Hafiz's bicycle.)", "(A torchlight and his mother's clinic card are in the basket.)", "(Why does he need a torchlight?)", who="player"), name="Basikal Hafiz"),
            prop(1, 4, "bench"), prop(6, 7, "chicken", talk=[say("Petok!")], name="Ayam")],
  "npcs": [{"id": "sharvin", "name": "Uncle Sharvin", "sprite": "sharvin", "x": 5, "y": 3, "mark": "nasi",
            "talk": [{"if": "nasi", "then": [say("Ah, Adi! The nasi lemak! Your mak's sambal is the best in the kampung.", "Thank you, ah. Tell her I said terima kasih."), {"unset": "nasi"}, {"set": "delivered"}],
                      "else": [{"if": "delivered", "then": [say("Busy morning! Everyone sits here and talks and talks.")], "else": [say("Morning, Adi! Where's your mak's nasi lemak today?")]}]}]},
           {"id": "kiah", "name": "Mak Cik Kiah", "sprite": "makcik", "x": 2, "y": 5,
            "talk": clue("kiah", "Adi! Come. Why the long face?", who=None)[:0] + [{"if": "star:kiah", "then": [say("Has anyone asked Hafiz how he is?")], "else": [
                say("Adi! Come. Why the long face?"), say("Everyone's talking about Hafiz.", who="player"),
                say("When people gossip here, I change the topic. \"Nak tambah kuih?\""), say("Haha, does that work?", who="player"),
                say("Every time! And if I have nothing good to say, I stay silent.", "But has anyone asked Hafiz how he is?"), {"star": "kiah"}, say("(Clue noted ★)", who="player")]}]},
           {"id": "pakmat", "name": "Pak Mat", "sprite": "pakmat", "x": 12, "y": 4,
            "talk": [{"if": "star:pakmat", "then": [say("Remember: check the news first.")], "else": [
                say("Last week someone said the bridge had collapsed. The whole kampung panicked!"), say("Was it true?", who="player"),
                say("Tak pun! Nobody checked. When you hear news, check if it's true first.", "Then someone told Pak Long that Pak Su hates him, and told Pak Su the same thing."),
                say("Why would anyone do that?", who="player"), say("To make them fight. That's called namimah."), {"star": "pakmat"}, say("(Clue noted ★)", who="player")]}]},
           {"id": "hafiz", "name": "Hafiz", "sprite": "hafiz", "x": 7, "y": 4, "mark": "boss",
            "talk": [{"if": "boss", "then": [say("Hafiz... I'm sorry. I listened to what everyone said about you, and I didn't ask you first.", who="player"),
                        say("...Thanks, Adi. Nobody asked me before."), say("Want me to help carry your mum's medicine tonight?", who="player"), say("Okay. Thank you."),
                        {"fade": "out"}, {"banner": "End of Act 1", "sub": "Jaga lidah. Ask before you judge."}, {"fade": "in"}],
                      "else": [{"if": "star:bike", "then": [{"if": "star:hafiz", "then": [say("I know what everyone says about me.")], "else": [
                          say("Hafiz, are you okay?", who="player"), say("My mum is sick. At night I use the torchlight to fetch her water and medicine.", "So I fall asleep in class. I know what everyone says about me."), {"star": "hafiz"}, say("(Clue noted ★)", who="player")]}],
                        "else": [say("...", "(Hafiz looks tired. He doesn't want to talk.)")]}]}]}]}

maps["padang"] = {"name": "Padang & Sekolah", "edges": {"up": "simpang", "left": "ayam"},
  "layout": L("########=#######", "#.......=......#", "#.......=......#", "#.......=......#", "#.......=......#", "#.......=......#", "=========......#", "#~~~.........f.#", "################"),
  "buildings": [{"x": 1, "y": 1, "w": 6, "h": 4, "art": "padang", "solid": False}, {"x": 10, "y": 1, "w": 5, "h": 4, "art": "sekolah"}],
  "props": [prop(9, 5, "board", talk=clue("school", "WORRIED ABOUT A FRIEND?", "Telling someone who can help is different from gossip. Talk to a teacher you trust."), name="Notis pagar sekolah"),
            prop(10, 6, "fence"), prop(11, 6, "fence"), prop(13, 6, "fence"), prop(14, 6, "fence"),
            prop(7, 5, "bench", talk=[say("(The football field. Nobody's playing yet.)", who="player")], name="Bangku")],
  "npcs": [{"id": "amir", "name": "Amir", "sprite": "amir", "x": 4, "y": 7,
            "talk": [{"if": "star:amir", "then": [say("A secret is an amanah.")], "else": [
                say("Last year my best friend told me a secret. I told the whole kampung."), say("What did you do after that?", who="player"),
                say("I asked Allah for forgiveness first. Then I said sorry to him.", "A secret is an amanah. I should have kept it."),
                say("So why are you talking about Hafiz?", who="player"), say("...Oh."), {"star": "amir"}, say("(Clue noted ★)", who="player")]}]}]}

minigames = {
  "duel": {"type": "quiz", "title": "Nana's Duel (tutorial)", "wrong": "Hah! Wrong! Try again.",
           "questions": [{"q": "DRAFT: Which key do you press to talk to people and read signs?", "choices": ["Space or E", "Q", "Shift"], "answer": 0, "explain": "Space or E. Look for the ▼ above things."},
                         {"q": "DRAFT: Where can you learn new things in the kampung?", "choices": ["Signs and boards, and by talking to people", "Nowhere", "Only at school"], "answer": 0, "explain": "Read every board and talk to everyone!"}],
           "source": "DRAFT tutorial: content team to replace", "success": "Okay okay, you win this time."},
  "boss": {"type": "quiz", "title": "Ustaz Airil's Quiz", "wrong": "Aduh, that's not right! Go back and look for it.",
           "questions": [{"q": "What is ghibah?", "choices": ["Saying something true about a person that they would dislike", "Saying something untrue about a person", "Telling a teacher you are worried about a friend"], "answer": 0, "explain": "Betul! So you were listening! Even if it's true, it's still ghibah."},
                         {"q": "What is fitnah?", "choices": ["Keeping a secret", "Saying something about a person that is not true", "Changing the topic"], "answer": 1, "explain": "Betul! So you were listening!"},
                         {"q": "Someone tells Pak Long that Pak Su hates him, to make them fight. What is that called?", "choices": ["Amanah", "Namimah", "Sabar"], "answer": 1, "explain": "Betul! That's namimah."},
                         {"q": "Surah Al-Hujurat, verse 12 compares ghibah to...", "choices": ["Eating the flesh of your dead brother", "Breaking a promise", "Being late for school"], "answer": 0, "explain": "Betul! Allah tells us not to do ghibah."},
                         {"q": "Your friend tells you a secret. A secret is an...", "choices": ["Amanah", "Ghibah", "Fitnah"], "answer": 0, "explain": "Betul! Keep it."},
                         {"q": "You are worried about a friend. Is telling a teacher you trust gossip?", "choices": ["Yes, it's always gossip", "No, telling someone who can help is different"], "answer": 1, "explain": "Betul! That's asking for help, not gossip."}],
           "source": "Sahih Muslim 2589; Surah Al-Hujurat 49:12 (content team draft)", "success": "Alhamdulillah, you remembered!"}}

c = {"_howto": old.get("_howto"), "title": "PLACEHOLDER Game Title", "player": {"name": "Adi"}, "totalStars": 9,
     "start": {"map": "bilik", "at": [2, 2], "script": [
        {"fade": "in"}, {"banner": "Act 1", "sub": "Jaga Lidah"},
        say("(Zzz...)", who="player"), {"emote": "mother", "icon": "!"}, {"shake": 300}, {"move": "mother", "to": [3, 3], "speed": 160},
        say("ADI! Bangun! It's already bright outside!", "Sleeping again after Subuh? How many times Mak has told you?", who="mother"),
        say("(Uh oh.)", who="player"), {"move": "mother", "to": [6, 3]},
        say("Come here. I need you to do something.", who="mother")]},
     "maps": maps, "minigames": minigames, "cinematics": old["cinematics"]}
json.dump(c, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok", list(maps))
