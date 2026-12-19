# Source of truth for Drive mode's recorded callouts. Run to write data/drive-voice.json and a review sheet.
import json
SCCFD={
67:"Vineyard, Station 67. Battalion 68, down in South County. Engine 67 runs out of here.",
68:"Masten, Station 68, outside Gilroy. This is Battalion 68's headquarters, with Engine 68 and a water tender.",
69:"Treehaven, Station 69, south of Gilroy. Battalion 68. Engine 69, plus a water tender and a Type 3.",
70:"Casa de Fruta, Station 70, out on Pacheco Pass. Battalion 68. The farthest station out, running Type 3 Engine 370.",
71:"Cupertino, Station 71. Battalion 74. A truck company: Engine 71 and Truck 71, plus OES Engine 52-62.",
72:"Seven Springs, Station 72. Home of Safety 72, the Safety Officer, and the hazmat station: Haz Mat 72 and Breathing Support 72. Engine 72 too.",
73:"Saratoga, Station 73. Grouped under Safety 72. Engine 73 and Rescue 73, one of the department's three rescues, plus Type 3 Engine 373.",
74:"El Monte, Station 74, in Los Altos Hills. This is Battalion 74's headquarters. Rescue 74 runs here, and the crew cross-staffs Truck 74 and Engine 374.",
75:"Los Altos, Station 75. Battalion 74. Engine 75, plus Type 6 Engine 675.",
76:"Loyola, Station 76. Battalion 74. Engine 76 and a water tender.",
77:"Monta Vista, Station 77. Battalion 74. Engine 77, plus Type 3 Engine 377.",
78:"Quito, Station 78, covering Los Gatos and Monte Sereno. Grouped under Safety 72. Engine 78, plus Water Tender 78.",
79:"West Valley, Station 79, in Saratoga. Grouped under Safety 72. Engine 79 runs out of here.",
80:"Sunnyoaks, Station 80, in Campbell. Battalion 83. Engine 80, plus Type 6 Engine 680.",
81:"Campbell, Station 81. Battalion 83. Engine 81, with reserve Truck 181.",
82:"Shannon, Station 82, in Los Gatos. Battalion 83. Engine 82, plus Type 3 Engine 382.",
83:"Los Gatos, Station 83. This is Battalion 83's headquarters. Engine 83 and Rescue 83 run here.",
84:"Redwood, Station 84, up in Redwood Estates in the Santa Cruz Mountains. Battalion 83. Engine 84.",
85:"Winchester, Station 85. Battalion 83. No engine here. It's Truck 85, and the crew cross-staffs U-SAR 85, the urban search and rescue unit.",
}
NAMES={67:"Vineyard",68:"Masten",69:"Treehaven",70:"Casa de Fruta",71:"Cupertino",72:"Seven Springs",73:"Saratoga",74:"El Monte",75:"Los Altos",76:"Loyola",77:"Monta Vista",78:"Quito",79:"West Valley",80:"Sunnyoaks",81:"Campbell",82:"Shannon",83:"Los Gatos",84:"Redwood",85:"Winchester"}
OFD={
1:"Station 1, Battalion 2 headquarters. Engine 1, Truck 1, and Rescue 1. Dispatch is here too.",
2:"Station 2, near Jack London Square. Battalion 2. The water rescue station, with the boats. Engine 2.",
3:"Station 3, Battalion 2. The hazmat station, with Haz Mat 1 through 4. Engine 3 and Truck 3.",
4:"Station 4, on International Boulevard. Battalion 4. Engine 4 and Truck 2.",
5:"Station 5, on 34th Street. Battalion 2. Engine 5.",
6:"Station 6, up in the hills on Colton Boulevard. Battalion 4. Engine 6, plus a Type 6 wildland engine.",
7:"Station 7, on Amito Avenue. Battalion 2. Engine 7, plus a Type 3 wildland engine.",
8:"Station 8, in Temescal. Battalion 4. Engine 8 and Truck 5.",
10:"Station 10, on Santa Clara Avenue. Battalion 2. Engine 10.",
12:"Station 12, on Alice Street. Battalion 2. Engine 12.",
13:"Station 13, in the Fruitvale. Battalion 4. Engine 13.",
15:"Station 15, on 27th Street. Battalion 2. Engine 15, Truck 4, and Water Tender 2.",
16:"Station 16, on 13th Avenue. Battalion 4. Engine 16, plus a ready reserve engine.",
17:"Station 17, on High Street. Battalion 4 headquarters. Engine 17, plus a Type 3 wildland engine.",
18:"Station 18, on Bancroft Avenue. Battalion 3. Engine 18 and Truck 6.",
19:"Station 19, on Miles Avenue in Rockridge. Battalion 4. Engine 19 and the Air Van.",
20:"Station 20, on 98th Avenue. Battalion 3 headquarters. Engine 20 and Truck 7.",
21:"Station 21, up on Skyline Boulevard. Battalion 3. Engine 21, plus a Type 6.",
22:"Station 22, at the airport. Battalion 3. The crash rescue station, with five A-R-F-F rigs.",
23:"Station 23, on Foothill Boulevard. Battalion 3. Engine 23, plus a Type 6.",
24:"Station 24, in Shepherd Canyon. Battalion 4. Engine 24, a Type 3, and a water tender.",
25:"Station 25, on Butters Drive. Battalion 4. Engine 25, plus a Type 6 and the wildland hose depot.",
26:"Station 26, on 98th Avenue. Battalion 3. Engine 26, plus an OES Type 3 engine and a Type 6.",
27:"Station 27, on Pardee Drive near the airport. Battalion 3. Engine 27 and Water Tender 1.",
28:"Station 28, on Grass Valley Road. Battalion 3. Engine 28, plus a Type 6.",
29:"Station 29, on 66th Avenue. Battalion 3. Engine 29.",
}
SCCFD_TOWNS=["Campbell","Cupertino","Los Altos","Los Altos Hills","Los Gatos","Monte Sereno","Saratoga","San Martin"]
TOWNS=SCCFD_TOWNS+["San Jose","Santa Clara","Sunnyvale","Mountain View","Palo Alto","Milpitas","Morgan Hill","Gilroy",
 "Lexington Hills","Cambrian Park","Loyola","Fruitdale","Burbank","Stanford","Alum Rock","East Foothills",
 "Fremont","Newark","Union City","Hayward","San Leandro","San Lorenzo","Ashland","Cherryland","Fairview","Castro Valley","Sunol",
 "Oakland","Alameda","Piedmont","Emeryville","Berkeley","Albany"]
clips={}
for n,t in SCCFD.items():
    clips[f"s{n}-up"]="Coming up: "+t
    clips[f"s{n}"]=f"That's Station {n}, {NAMES[n]}."
for n,t in OFD.items():
    clips[f"o{n}-up"]="Coming up: Oakland Fire "+t
    clips[f"o{n}"]=f"That's Oakland Fire Station {n}."
for k,t in {"right":"On your right.","left":"On your left.","ahead":"Right ahead."}.items(): clips["dir-"+k]=t
for t in TOWNS:
    slug="t-"+t.lower().replace(" ","-")
    clips[slug]=f"Now entering {t}."+(" SCCFD's area." if t in SCCFD_TOWNS else "")
clips["t-uninc"]="Now entering an unincorporated area."
json.dump({"voice":"Eryn (ElevenLabs)","clips":clips},open("data/drive-voice.json","w"),indent=1)
chars=sum(len(v) for v in clips.values())
md=["# Drive mode callout scripts","",f"{len(clips)} clips, {chars:,} characters (about {chars:,} of the 9,903 free credits left this month).","",
 "How a callout plays: about a mile out it plays the full **Coming up** line, with the battalion and apparatus. As you pass, it plays **On your right / On your left / Right ahead**, then a short reminder of which station it is. If you start out already close to a station, so the Coming up line never played, the passing callout plays the full line instead. Crossing a town line plays that town's line. Towns not listed stay quiet (on screen only).","",
 "## SCCFD stations",""]
for n in SCCFD: md+= [f"**{n} {NAMES[n]}**  ",f"Coming up: {clips[f's{n}-up'][11:]}  ",f"Passing: {clips[f's{n}']}",""]
md+=["## Oakland Fire stations",""]
for n in OFD: md+= [f"**OFD {n}**  ",f"Coming up: {clips[f'o{n}-up'][11:]}  ",f"Passing: {clips[f'o{n}']}",""]
md+=["## Direction pieces","","On your right. / On your left. / Right ahead.","","## Towns ("+str(len(TOWNS)+1)+")",""]
md+=["- "+clips["t-"+t.lower().replace(' ','-')] for t in TOWNS]+["- "+clips["t-uninc"]]
open("/tmp/claude-0/s/982746366708/scratchpad/Drive mode callout scripts.md","w").write("\n".join(md)+"\n")
print(len(clips),"clips",chars,"chars")
