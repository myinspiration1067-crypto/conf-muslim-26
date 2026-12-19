"""Content pass 2 (19 Dec, pan's playtest notes): English everywhere, guided flow
(nasi lemak -> Mak Cik Kiah -> Amir -> Hafiz -> Ustaz Airil), objectives, Hafiz's house, Tok Wan knowledge, map variety.
Applied once to content/act1.json; the JSON stays the source of truth."""
import json, re
P='content/act1.json'; c=json.load(open(P,encoding='utf-8')); M=c['maps']
def say(*l, who=None):
    d={"say":list(l)}
    if who is not None: d["who"]=who
    return d
def me(*l): return say(*l, who="player")
def npc(m,i): return next(n for n in M[m]['npcs'] if n['id']==i)
def L(*r): assert all(len(x)==16 for x in r) and len(r)==9, [len(x) for x in r]; return list(r)
def SFX(n): return {"sfx": n}
def clue(cid, *lines, who=None):
    return [{"if":f"star:{cid}","then":[say(*lines,who=who)],"else":[say(*lines,who=who),{"star":cid},SFX("clue"),me("(Clue noted ★)")]}]

c['title']="Kampung Stories"
c['sprites']={k:{"w":16,"h":20} for k in ("danial","nana","airil","mother","makcik","sharvin","pakmat","amir","hafiz","elder")}
c['totalStars']=9

b=M['bilik']
mom=npc('bilik','mother'); mom['name']="Ibu"; mom['mark']="!nasi&!delivered"
mom['talk']=[{"if":"nasi|delivered","then":[say("What are you waiting for? Go, quickly!")],"else":[say("The nasi lemak is on the table. Take it and go!")]}]
for p in b['props']:
    if p['art']=='bed': p['talk']=[me("(Oh no... it's so bright already. I overslept after Subuh again.)")]
    if p['art']=='table': p['talk']=[{"if":"nasi|delivered","then":[me("(I already took the nasi lemak.)")],"else":[me("(Nasi lemak for Uncle Sharvin's stall.)"),{"set":"nasi"},SFX("item"),me("(Got: Nasi lemak)")]}]
b['events']=[{"id":"door","x":4,"y":5,"w":2,"h":1,"if":"!nasi&!delivered","once":False,"script":[say("Danial! Don't forget the nasi lemak!",who="mother"),{"move":"player","to":[4,4],"speed":120}]}]
c['start']={"map":"bilik","at":[2,2],"script":[
  {"fade":"in"},{"banner":"Act 1","sub":"Guard Your Tongue"},me("(Zzz...)"),
  {"emote":"mother","icon":"!"},{"shake":300},SFX("alert"),{"move":"mother","to":[3,3],"speed":160},
  say("Danial! Do you know what time it is? Subuh ended ages ago. Always sleeping!","Go and send this nasi lemak to Uncle Sharvin's stall. Don't dawdle!",who="mother"),
  me("Okay, Ibu! I'm going now."),{"move":"mother","to":[6,3]},
  say("Tip: walk with the arrow keys or WASD. Press Space or E to talk to people and check anything marked ▼.",who="")]}

a=M['ara']
for p in a['props']:
    if p['art']=='sign': p['talk']=[say("JALAN ARA BERJAYA","Housing area.")]; p['name']="Road sign"

k=M['kebun']; k['name']="Wakaf Garden"
k['layout']=L("################","#..f...........#","#..............#","#.........vvvv.#","#.........vvvv.#","#.......=......#","#===============","#.......=...f..#","########=#######")
for p in k['props']:
    if p['art']=='chicken' and p['x']==11: p['y']=5
    if p['art']=='coconut' and p.get('talk'): p['talk']=[me("(Too high to climb. Ibu would be furious.)")]
k['props'].append({"x":14,"y":5,"art":"sign","name":"Garden sign","talk":[say("Community vegetable garden. Please don't pick the chillies!")]})
tw=npc('kebun','elder'); tw['sprite']="elder"; tw['mark']="!asked"
tw['talk']=[{"if":"asked","then":[say("Back again, Danial? Ask me anything about what you've learnt today.")],"else":[
  say("Assalamualaikum, Danial! I'm Tok Wan. I've lived in this kampung for seventy years.",
      "Everyone is whispering about Hafiz today. Whispers can hurt more than sticks.",
      "If you're confused about anything you learn today, like ghibah, fitnah, namimah or keeping secrets, come and ask me.",
      "I'll answer from what the boards and the people of this kampung teach, and tell you where it comes from."),{"set":"asked"}]},
  {"ask":True}]

mo=M['masjid_luar']
mo['layout']=L("################","#..............#","#..............#","#..............#","#..............#","#....kkkkkk....#","===============#","#.......=......#","########=#######")

ay=M['ayam']
ay['layout']=L("########=#######","#.......=......#","#.......=......#","#.......=......#","#.......=......#","#.......=......#","#kkkkkkkkkkkkkkk","#.......=...f..#","################")
ay['props']=[p for p in ay['props'] if p['art']!='bike']
ay['events']=[{"id":"gossip","x":1,"y":4,"w":14,"h":4,"script":[
  SFX("alert"),say("That Hafiz boy is so lazy. Always sleeping in class!",who="Villager"),
  say("Probably plays games until morning.",who="Villager"),me("(Is that true? Hafiz isn't like that...)")]}]
sh=npc('ayam','sharvin')
sh['talk']=[{"if":"nasi","then":[say("Oh, Danial! Thank you for bringing the nasi lemak.","Just put it there first. Walk carefully, okay!"),{"unset":"nasi"},{"set":"delivered"},SFX("item"),
                                 {"emote":"kiah","icon":"!"},SFX("alert"),say("Danial! Come here, come and eat first!",who="kiah")],
             "else":[{"if":"delivered","then":[say("Walk carefully, okay!")],"else":[say("Morning, Danial! Where's your Ibu's nasi lemak today?")]}]}]
ki=npc('ayam','kiah'); ki['mark']="delivered&!star:kiah"
ki['talk']=[{"if":"star:kiah","then":[say("Amir was talking about Hafiz too. He's fishing by the river past the field. Go east.")],
  "else":[{"if":"delivered","then":[
    say("Danial! Eat first. Why the long face?"),me("Everyone's talking about Hafiz."),
    say("When people gossip here, I change the topic. 'Want to add any kuih?'"),me("Haha, does that work?"),
    say("Every time! And if I have nothing good to say, I stay silent.","But has anyone asked Hafiz how he is?"),{"star":"kiah"},SFX("clue"),me("(Clue noted ★)"),
    say("Amir was talking about Hafiz just now. He's fishing by the river, past the field. Go east.")],
   "else":[say("Send your Ibu's nasi lemak to Uncle Sharvin first, then come and eat!")]}]}]
pm=npc('ayam','pakmat')
pm['talk']=[{"if":"star:pakmat","then":[say("Remember: check the news first.")],"else":[
  say("Last week someone said the bridge had collapsed. The whole kampung panicked!"),me("Was it true?"),
  say("Not at all! Nobody checked. When you hear news, check if it's true first.","Then someone told Pak Long that Pak Su hates him, and told Pak Su the same thing."),
  me("Why would anyone do that?"),say("To make them fight. That's called namimah."),{"star":"pakmat"},SFX("clue"),me("(Clue noted ★)")]}]
for p in ay['props']:
    if p['art']=='board2': p['talk']=clue("kedai","DON'T BACKBITE!","\"I didn't say his name\" is not an excuse. If people know who you mean, it can still hurt him."); p['name']="Kedai Pak Mat's board"

pd=M['padang']
pd['layout']=L("########=#######","#.......=......#","#.......=......#","#.......=......#","#.......=......#","#.......=......#","=========......#","#~~~zzz......f.#","################")
am=npc('padang','amir'); am['mark']="star:kiah&!star:amir"
am['talk']=[{"if":"star:amir","then":[say("Go and see Hafiz yourself. His house is at the junction, north of here.")],
  "else":[{"if":"star:kiah","then":[
    say("Last year my best friend told me a secret. I told the whole kampung."),me("What did you do after that?"),
    say("I asked Allah for forgiveness first. Then I said sorry to him.","A secret is an amanah. I should have kept it."),
    me("So why are you talking about Hafiz?"),say("...Oh."),{"star":"amir"},SFX("clue"),me("(Clue noted ★)"),
    me("(I should go and see Hafiz myself. His house is at the junction, up north.)")],
   "else":[say("Shh... the fish are biting.")]}]}]

sp=M['simpang']; sp['name']="Junction · Hafiz's House"
sp['layout']=L("########=#######","#.......=..~~~.#","#.......=..~~~.#","#.......=......#","#.......=......#","#..==...=......#","=========......#","#.......=...f..#","########=#######")
sp['buildings']=[{"x":1,"y":1,"w":6,"h":4,"art":"house"}]
sp['props']=[p for p in sp['props'] if not (p['art'] in ('coconut','banana') and p['x']<8)]
sp['props'].append({"x":1,"y":5,"art":"bike","name":"Hafiz's bicycle","talk":[{"if":"star:bike","then":[me("(The torchlight and his mother's clinic card.)")],"else":[
  me("(Hafiz's bicycle.)","(A torchlight and his mother's clinic card are in the basket.)","(Why does he need a torchlight?)"),{"star":"bike"},SFX("clue"),me("(Clue noted ★)")]}]})
hafiz_bike=[me("Hafiz, are you okay?"),say("My mum is sick. At night I use the torchlight to fetch her water and medicine.","So I fall asleep in class. I know what everyone says about me."),
            {"star":"hafiz"},SFX("clue"),me("(Clue noted ★)"),say("Ustaz Airil was looking for you. He's at the masjid, north of here.")]
hafiz_none=[say("..."),me("(Hafiz looks tired. He doesn't want to talk.)"),{"if":"star:amir","then":[me("(His bicycle is right there. Nana said: go look, don't guess.)")]}]
hafiz_end=[me("Hafiz... I'm sorry. I heard what everyone said about you, and I didn't ask you first."),
      say("...Thanks, Danial. Nobody asked me before."),me("Want me to help carry your mum's medicine tonight?"),say("Okay. Thank you."),
      {"set":"ended"},SFX("win"),{"fade":"out"},{"banner":"End of Act 1","sub":"Guard your tongue. Ask before you judge."},{"fade":"in"},
      say("Thank you for playing Act 1! Act 2 is coming soon.",who="")]
hafiz_talk=[{"if":"boss","then":hafiz_end,"else":[{"if":"star:hafiz","then":[say("Ustaz Airil was looking for you. He's at the masjid, north of here.")],
            "else":[{"if":"star:bike","then":hafiz_bike,"else":hafiz_none}]}]}]
sp['npcs']=[{"id":"hafiz","name":"Hafiz","sprite":"hafiz","x":6,"y":5,"mark":"star:amir&!star:hafiz","talk":hafiz_talk}]

def chain(pairs, final):
    out=final
    for cond, lines in reversed(pairs): out=[{"if":cond,"then":[say(*lines)],"else":out}]
    return out
hints=chain([("!star:surau",["Start with the notice board outside the surau."]),("!star:wakaf",["Read the wooden sign at the wakaf, west of the masjid."]),
             ("!star:pakmat",["Talk to Pak Mat at his kedai on Jalan Ayam Pilah."]),("!star:kedai",["Read the board outside Kedai Pak Mat."]),
             ("!star:kiah",["Mak Cik Kiah at the warung has something to teach you."]),("!star:amir",["Amir is fishing by the river past the field."]),
             ("!star:school",["Read the notice at the school gate."]),("!star:bike",["Look at Hafiz's bicycle. Don't guess."])],
            [say("Talk to Hafiz at his house by the junction.")])
u=M['masjid']['npcs'][0]; u['name']="Ustaz Airil"; u['sprite']="airil"; u['mark']="star:hafiz&!boss"
u['talk']=[{"if":"boss","then":[say("Go on, Danial. Make things right with Hafiz.")],"else":[{"if":"allStars",
  "then":[{"if":"tried","then":[say("Back already? Let's try that one again.")],
           "else":[{"shake":250},SFX("alert"),{"cinematic":"ustaz_scold","fx":"shake","say":["Danial! I taught you this in class.","Were you listening, or sleeping? LET ME QUIZ YOU!"]},{"set":"tried"}]},
          {"minigame":"boss","then":[{"set":"boss"},SFX("win"),{"cinematic":"ustaz_calm","say":["Alhamdulillah, you remembered!","Now do the hard part. Go and make things right with Hafiz."]}],
                             "else":[say("Aduh, that's not right! Go back and look for it.")]+hints}],
  "else":[say("Eh, Danial! You haven't seen the whole kampung yet. Go and look around.")]+hints}]}]
M['masjid']['events'][0]['script'][1]=say("Assalamualaikum, Danial.",who="ustaz")
M['masjid']['props'][0]['talk']=[me("(Maghrib class schedule. Ustaz Airil: Guard Your Tongue.)")]; M['masjid']['props'][0]['name']="Notice board"

c['objectives']=[
 {"text":"Take the nasi lemak from the table.","until":"nasi|delivered"},
 {"text":"Bring the nasi lemak to Uncle Sharvin's stall (Jalan Ayam Pilah, south).","until":"delivered"},
 {"text":"Mak Cik Kiah is calling you at the warung.","until":"star:kiah"},
 {"text":"Find Amir fishing by the river, past the field (east).","until":"star:amir"},
 {"text":"Visit Hafiz at his house by the junction.","until":"star:hafiz"},
 {"text":"Ustaz Airil is at the masjid (north). Read every board on the way!","until":"boss"},
 {"text":"Make things right with Hafiz.","until":"ended"},
 {"text":"Act 1 complete. Thank you for playing!","until":"never"}]
c['knowledge']=[
 {"text":"Ghibah is saying something about a person that they would dislike, even if it is true. Fitnah is saying something about them that is not true.","source":"Sahih Muslim 2589 (surau notice board)"},
 {"text":"Allah tells us not to do ghibah. It is compared to eating the flesh of your dead brother.","source":"Surah Al-Hujurat, verse 12 (wakaf sign)"},
 {"text":"'I didn't say his name' is not an excuse. If people know who you mean, it can still hurt him.","source":"Board outside Kedai Pak Mat"},
 {"text":"Telling someone who can help, like a teacher you trust, is different from gossip.","source":"School gate notice"},
 {"text":"When you hear news, check if it is true first. Carrying stories between people to make them fight is called namimah.","source":"Pak Mat"},
 {"text":"When people gossip, change the topic. If you have nothing good to say, stay silent. Ask the person how they are.","source":"Mak Cik Kiah"},
 {"text":"If you gossiped and regret it, ask Allah for forgiveness first, then say sorry. A secret is an amanah: keep it.","source":"Amir"}]
js=json.dumps(c,ensure_ascii=False)
js=js.replace("Lain kali aku menang! Pergi la hantar nasi lemak tu.","Next time I'll win! Go and deliver that nasi lemak.").replace("Okay okay, kau menang!","Okay okay, you win!")
c=json.loads(js)
json.dump(c,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
for m in re.findall(r'"(?:[^"\\]|\\.)*"', js):
    if re.search(r"\b(aku|kau|nak|dah|pergi|jom|lagi|cepat|hantar|kat|ibu kamu)\b", m, re.I): print("MALAY?", m[:100])
print("ok")
