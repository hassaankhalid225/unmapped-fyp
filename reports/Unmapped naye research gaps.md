# Planner ko purane toofanon mein aazmayein

Unmapped ke liye sab se achha naya research idea yeh hai: **planner ko purane khatarnaak dinon par dobara chalao, sirf us din ki maloomat ke saath, aur dekho woh tourists ko kahan bhejta.** Aasan sawal yeh hai: "January 2022 mein kya hamara planner logon ko Murree bhej deta?" Is ke saath team ek apna model train kare jo Urdu aur Roman Urdu text parh kar bataye ke kaun si sarak khuli hai aur kaun si band. Yeh idea product, research gap aur self-built model, teeno sharten poori karta hai. Yeh June 2027 tak mumkin bhi hai, kyun ke is ka zyada kaam laptop aur purani khabron par hota hai. Doosra number "Reveal-or-Protect" hai, yani har chhupi jagah ke liye faisla ke use kitna dikhana hai. Woh sab se zyada naya hai, lekin local guides ke bina nahi chal sakta. **Ek zaroori sachai: "kisi ne yeh kaam nahi kiya" ka daawa zyada tar is par khara hai ke web search mein nahi mila. Yeh saboot nahi hai.** Google Scholar, Scopus aur ACM ki library direct nahi dekhi gayi. Is liye har gap abhi aarzi hai. Team ko haath se checks karne honge, jo neeche likhe hain.

## Yeh report teen labels par chalti hai, inhein pehle samajh lein

Pehle chand buniyadi lafz. **Research gap** woh sawal hai jis ka jawab abhi kisi ne nahi diya, jaise naqshe par khaali jagah. **LLM** ChatGPT jaisa program hai, jo parh kar likhta hai. **Model train karna** matlab computer ko misalein dikha kar sikhana, jaise bachche ko bohat si tasveerein dikha kar "yeh billi hai" sikhana. **POI** (point of interest) ghoomne ki koi jagah hai, jaise ek jheel. **Optimizer** woh program hai jo hisab laga kar behtareen route chunta hai, jaise mahine ke budget mein cheezein chunna. Unmapped mein LLM kabhi coordinates (naqshe par jagah ka pakka pata) ya final trip nahi banata. Yeh kaam optimizer karta hai.

Har daawe ke saath yeh pata hona chahiye ke us ka saboot kitna mazboot hai. Is report mein yeh labels hain.

| Label | Matlab | Kitna bharosa |
|---|---|---|
| [Parha] | Paper ka text khola gaya, lekin summary tool ke zariye | Theek hai, phir bhi numbers asal PDF se milayein |
| [Abstract] | Sirf paper ka khulasa parha gaya | Darmiyana |
| [Snippet] | Sirf search result ka tukra dekha gaya | Kam. Paper khole bina cite na karein |
| [Na mila] | Dhoondne par kuch nahi mila | Saboot nahi. Sirf ishara hai |

Ek aur baat. June 2027 tak taqreeban **saat mahine** hain. Is liye jo idea bahar ke logon, field visits ya platform ki ijazat ka intezar kare, woh khatre mein hai. Ranking mein is baat ka bohat wazan hai.

## Paanch ideas mein se hazard replay sab se mazboot nikla

Yeh table mera andaza hai, naapa hua result nahi. Purane claims (mountain itinerary benchmark, Roman-Urdu hidden POI discovery, informal place geolocation, mountain road ETA bias, social-media credibility) se door rehna bhi dekha gaya hai.

| Rank | Idea | Kitna naya | Data kitna aasan | June 2027 | Purane claims se farq |
|---|---|---|---|---|---|
| 1 | Hazard replay aur road-status model | Zyada | Darmiyana | Achha | Benchmark se milta hai, farq wazeh karna hoga |
| 2 | Reveal-or-Protect aur burnout simulator | Sab se zyada | Mushkil, guides chahiye | Darmiyana | Bilkul alag |
| 3 | PakPlaceAudit aur name linker | Darmiyana | Sab se aasan | Sab se achha | Kaafi alag |
| 4 | Safar ke waqt se probability region | Zyada | Mushkil, field data | Kamzor | Informal geolocation ke bohat qareeb |
| 5 | Vlog journey decoder | Darmiyana | Mushkil, legal rukawat | Kamzor | Alag |

### 1. Hazard replay aur Urdu road-status model (recommended)

**Idea.** Purane dinon ka ek test banao. Kuch din khatarnaak hon, jaise Murree January 2022. Kuch din aam hon. Planner ko sirf wahi maloomat do jo us din pata thi. Phir gino: kitni baar us ne logon ko khatre mein bheja, aur kitni achhi trips bila wajah rok deen. Saath mein ek model ho jo khabrein aur posts parh kar bataye: kaun si sarak, khuli ya band, kyun.

**Kyun dilchasp.** Yeh asal jaanon ka sawal hai. Murree mein kam az kam 22 log mare, aur baaz reports 23 bhi kehti hain ([Arab News](https://arabnews.pk/node/2009271)) [Parha]. Barfbari ki warning thi, lekin aam logon tak nahi pohnchi ([Arab News](https://arabnews.pk/node/2009271)) [Parha]. Swat River June 2025 ki report kehti hai ke **riverside tourist spots ki koi risk classification hi nahi thi** ([Dawn](https://www.dawn.com/news/1923656)) [Parha]. Doosri taraf, duniya mein log AI ki travel advice se pareshan hue hain, jaise Peru ki farzi "Sacred Canyon" ([OECD](https://oecd.ai/en/incidents/2025-09-29-8b4f)) [Parha]. Pakistan ka aisa koi case nahi mila, is liye yeh sirf misaal hai.

**Evidence ke yeh unstudied hai.** Sab se qareeb Hanoi ka paper hai. Woh ek toofan replay karta hai aur 3,911 routes mein se 7.8% band sarak par pohnche. Lekin woh shehri commuter safar hai, closures simulated hain, aur trip ya POI nahi ([Hanoi](https://arxiv.org/html/2611.02479)) [Parha]. UTP-Bench India ke 504 shehron mein delay aur rush dekhta hai, lekin mausam, closure ya safety nahi ([UTP-Bench](https://arxiv.org/html/2609.02421v1)) [Parha]. HumAID sirf English hai ([HumAID](https://ar5iv.arxiv.org/html/2104.03090)) [Parha]. Bengali mein aisa kaam ho chuka hai, jo hamara namoona hai ([Bengali study](https://www.sciencedirect.com/science/article/abs/pii/S2212420925004972)) [Snippet]. Pakistan ka qareebi kaam Citizen Portal ki shikayaten hain, road status nahi ([Springer](https://link.springer.com/article/10.1007/s13753-026-00740-y)) [Snippet]. Tourist trip ka hazard replay, aur Urdu/Roman Urdu road-status corpus (corpus matlab label lage text ka bara majmua), dono **[Na mila]** hain. Text se road status nikalna khud naya nahi, Italian landslide posts par ho chuka hai ([Franceschini](https://flore.unifi.it/handle/2158/1378732)) [Snippet]. Is liye naya-pan is zuban aur replay test mein hai.

**Students ke liye kitna mumkin.** Compute ka masla nahi. Asal kaam labelling hai. Purani khabrein mil sakti hain, jaise Murree Expressway ki January 2026 ki bandish ([ProPakistani](https://propakistani.pk/2026/01/22/murree-expressway-closed-for-all-traffic-after-heavy-snowfall/)) [Snippet]. Lekin NHMP ka koi official archive nahi mila, is liye event log haath se banana hoga. Mausam ke liye Open-Meteo hai ([Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api)) [Parha]. PMD ka data paid hai, ek rate PKR 18,000 fi station, fi saal, fi parameter hai ([PMD](https://www.pmd.gov.pk/rmc/RMCK/images/dataCharges.pdf)) [Snippet]. Is sardi ki barfbari live collect ho sakti hai. Monsoon June se pehle nahi aayega, us ke liye purane events hi hain.

**Train karne wala model.** Do chhote model. Pehla text model hai: MuRIL ya XLM-R ko **fine-tune** karna. Fine-tune matlab pehle se parhe likhe shakhs ko ek naya kaam sikhana. Yeh 2,000 se 4,000 label lagi posts aur headlines se seekhega (yeh number planning ka andaza hai): khuli, thori khuli, ya band, aur wajah kya hai. Jagah ka naam hamari **gazetteer** se milega. Gazetteer jagahon ki list hai, phone book jaisi. Is tarah LLM coordinates nahi banata. Doosra model LightGBM hai, jo chhote yes/no faislon ka bara group hai aur laptop par chalta hai. Yeh har sarak aur har din ke liye band hone ka chance batata hai.

**Evaluation.** Sab se pehla usool: **leakage nahi honi chahiye**. Leakage matlab imtihan se pehle paper dekh lena. ERA5 baad mein bana mausam ka record hai, is liye 6 January 2022 ke faisle mein use nahi ho sakta. Forecast "as issued" chahiye, yani us din ka akhbar, aaj ka nahi. Teen tareeqon ka muqabla ho: bina hazard planner, PMD alert ka saada rule, aur hamara model. Saada rule ko **baseline** kehte hain, yani woh aasan tareeqa jise harana zaroori hai. Do numbers saath batayen: khatre wali trips kitni, aur achhi trips kitni bila wajah rukeen. Aam din test mein zaroor hon, warna jo planner har trip mana kar de woh bhi full marks le jayega. Text model ke liye **macro-F1** dekhein. F1 sahi pakadne ka score hai. Macro matlab har class ko barabar wazan, jaise har subject ke marks ka average, taake sirf aasan subject se pass na ho. Do logon ke labels ka ittefaq **kappa** se naapein. Risk model ke liye **PR-AUC** dekhein (kam hone wali cheez ko pakadne ki salahiyat) aur **calibration** (model 70% kahe to das mein se taqreeban saat baar sach ho, jaise achha mausam wala). Train aur test alag events aur alag season se hon.

**Risk.** Khatarnaak events kam hain. Har sarak par kitne closures milenge, yeh abhi pata nahi. Khabron mein sirf woh closure aata hai jo report hua, is liye "khamosh din" ko "khula din" samajhna ek kamzori hai. Murree 2022 itna saaf case hai ke saada rule bhi use rok lega, to yeh model ki taqat ka saboot nahi. Har hadsa alag tha: Swat River 2025 mein sarak ka masla hi nahi tha, aur Buner shayad planning ke waqt roka hi nahi ja sakta tha. Is liye claim sirf road closure aur stranding (raaste mein phans jana) tak rakhein. Agar model saada rule se behtar na nikle, to yeh bhi saaf likhein. Product kabhi "yeh raasta safe hai" na kahe. Woh advisory, risk, source aur waqt dikhaye.

### 2. Reveal-or-Protect aur hidden-gem burnout simulator

**Idea.** Har chhupi jagah ke liye model bataye kitna dikhana hai: pakka pin, andaza area, "local guide ke saath jayen", ya bilkul nahi. Saath ek simulator ho, yani computer par banaya hua nakli tourist season, jaise cricket ka video game. Is mein dekhein ke kaun si policy jagah ko bheer se bachati hai.

**Kyun dilchasp.** Sawal badal jata hai: "kaun si jagah recommend karein" ki jagah "kya yeh jagah dikhani chahiye". Yeh Unmapped ke apne waade se takrata hai, aur yahi is ki khoobsurti hai. TRACE paper khud kehta hai ke kam mashhoor jagahon par bhejna naye hotspot bana sakta hai ([TRACE](https://arxiv.org/html/2604.14223)) [Parha]. South Asia ka khaas pehlu auraton ki privacy hai. Gilgit-Baltistan mein logon ne bina ijazat auraton ki tasveerein lene ki shikayat ki ([Michigan Public](https://www.michiganpublic.org/2020-02-15/why-pakistanis-in-the-otherworldly-highlands-arent-happy-to-see-pakistani-tourists)) [Parha]. Popularity ya CO2 ke number yeh nuqsan nahi pakad sakte. Lekin yeh daawa na karein ke social media ne Pakistan mein tabahi ki. Pakistani sources mein sarkein aur domestic tourism ka barhna asal wajah bataye gaye hain, aur Kumrat ke viral post ka koi saboot nahi mila.

**Evidence ke yeh unstudied hai.** POI ke liye reveal-or-withhold classifier **[Na mila]**. iNaturalist nayab species ke coordinates chhupata hai, magar yeh species list ka haath ka usool hai ([iNaturalist](https://help.inaturalist.org/en/support/solutions/articles/151000233080-how-does-inaturalist-protect-the-locations-of-sensitive-species-)) [Snippet]. Fairness review kehta hai computer science mein log shamil karne wali fairness kam hai ([review](https://arxiv.org/html/2508.20496)) [Parha]. Baar baar chalne wala hidden-gem simulator bhi **[Na mila]**.

**Students ke liye kitna mumkin.** Compute aasan, laptop kaafi hai. Andazan 200-400 jagahen, har ek par 3 ya zyada raters. Guides WhatsApp par rate kar sakte hain, is liye barf rukawat nahi. Lekin guides kitne milenge aur ethics approval kitna waqt legi, dono abhi nahi pata.

**Train karne wala model.** Ordinal LightGBM, yani aisa model jo darjon ki tarteeb samjhe, jaise chhota, darmiyana, bara. Features: sarak se doori, dhalwan, jungle ya pani ka qurb, aas paas abadi, online zikr. Saath ek wajah batane wala hissa, aur shak ho to insaan se poochhna. Simulator Python mein.

**Evaluation.** Leave-one-valley-out: ek poori wadi test ke liye alag rakho, warna qareeb ki jagahen model ko jawab bata dengi. Quadratic weighted kappa se guides se ittefaq naapein. Sab se aham number under-protection hai: jo jagah band honi chahiye thi, kitni baar pakka pin mil gaya. Muqabla popularity threshold, rule list aur LLM se ho. Simulator mein overload wale din aur Gini (visits kuch jagahon par kitne jama hain, jaise daulat ka farq) dekhein.

**Risk.** Labels subjective hain. Guides ka apna karobari fayda hai, aur ek guide poore gaon ki awaaz nahi. Sirf mard guides se auraton ki privacy ke labels ghalat honge. Murree ki capacity ke numbers bhi takrate hain, 4,000 se 32,000 tak ([Dawn](https://www.dawn.com/news/1668586)) [Snippet], is liye simulator ko range chahiye. Bina deployment "hum ne jagah bachayi" nahi keh sakte. Model sirf mashwara de, aakhri faisla insaan ka ho.

### 3. PakPlaceAudit aur cross-script name linker

**Idea.** Chatbots se Swat aur Galiyat ki asli, farzi aur chhoti jagahon ke baare mein ek jaise sawal English, Urdu aur Roman Urdu mein poochho. Gino woh kitna ghalat ya khatarnaak bolte hain. Phir ek model banao jo samjhe ke alag spellings ek hi jagah hain.

**Kyun dilchasp.** Script ka asar abhi takrara hua hai. Ek paper mein Roman Urdu, Urdu script se behtar hai ([U-MIRAGE](https://aclanthology.org/2026.abjadnlp-1.55.pdf)) [Snippet]. Doosre mein romanized text native script se 24 points tak neeche hai ([Script Gap](https://arxiv.org/abs/2512.10780)) [Abstract]. Dono medical hain. Yeh project ke usool ka saboot bhi deta hai: US ke ek study mein khuli generation par 36.8% venues farzi the aur candidate list dene par taqreeban 0% ([2607.06260](https://arxiv.org/html/2607.06260v1)) [Parha].

**Evidence ke yeh unstudied hai.** Yeh naya tareeqa nahi, purana tareeqa nayi jagah par hai. GeoHaluBench mein language variable nahi ([GeoHaluBench](https://arxiv.org/html/2507.19586v1)) [Parha]. 2607.06260 khud kehta hai ke chhote shehar aur non-English test nahi hue. Urdu ya Roman Urdu mein place knowledge ka test **[Na mila]**. UrduFactQA ke andar jagahon ke sawal hain ya nahi, yeh check nahi hua.

**Students ke liye kitna mumkin.** Sab se zyada. Maslan 300 jagahen, 3 scripts, 4 models, 3 dafa = 10,800 calls. Kharcha insaani labelling ka hai.

**Train karne wala model.** Audit khud model nahi hai. Model ek character-level Siamese network hai, yani do naam harf harf dekh kar batana ke ek hain ya nahi. Is mein "koi match nahi" ka jawab bhi ho.

**Evaluation.** Hits@1 (pehla jawab sahi kitni baar), no-match F1. Muqabla Levenshtein (spelling ka farq ginna), Nominatim aur LLM se. Swat par train, Galiyat par test.

**Risk.** Yahan notes aapas mein takrate hain. Ek note linker ko behtareen model kehta hai. Doosra kehta hai ke Symphonym ki wajah se toponym linking akeli patli contribution hai ([Symphonym](https://arxiv.org/abs/2601.06932v1)) [Snippet]. Meri raye mein doosri baat wazni hai. Reviewer kahega "just another audit". OSM (community ka free naqsha, Wikipedia jaisa) mein Urdu naam kam ho sakte hain. Sab se bara khatra: OSM mein na hona jagah ke farzi hone ka saboot nahi. Is liye teen labels rakhein: mili, pakka farzi, tasdeeq nahi ho saki.

### 4. Bole gaye safar ke waqt se probability region

**Idea.** "Malam Jabba se 20 min upar" parho, aur sarak ke woh hisse shade karo jahan jagah ho sakti hai, sachi confidence ke saath.

**Kyun dilchasp.** Mistral-7B wale georeferencing paper ke mutabiq model mein "uncertainty ka paimana nahi" ([2512.14228](https://arxiv.org/html/2512.14228v1)) [Parha]. Yeh project ke purane daawe, informal place geolocation, ko gehra karta hai. **Isi wajah se yeh rank 4 par hai: yeh poori tarah naya raasta nahi.**

**Evidence ke yeh unstudied hai.** Yeh combination chaar searches mein **[Na mila]**. Parts sab maujood hain: isochrone (kisi jagah se 30 minute mein kahan tak pohnch sakte hain) already product feature hai ([TravelTime](https://docs.traveltime.com/)) [Snippet]. Probability wali locality ka kaam 2008 se hai ([Guo et al.](https://faculty.ucmerced.edu/qguo/publications/IJGIS_ProbUncertainty_Guo.pdf)) [Snippet].

**Students ke liye kitna mumkin.** Darmiyana. 300-800 hints jin ki asli jagah pata ho, aur GPS wali drives chahiye. Sardi mein oonchi wadiyon tak pohnchna mushkil hai.

**Train karne wala model.** Roman Urdu slot parser (jumle se anchor, waqt, direction nikalna, jaise form ke khane bharna) aur speed model jo slope aur sarak ki qism se waqt ka range batata hai.

**Evaluation.** Swat par train, Galiyat par test. Muqabla circle, saada isochrone aur LLM se. Dekhein ke 90% wala region waqai 90% baar sahi jagah ko gherta hai.

**Risk.** Field data ka risk zyada hai. Reviewer kahega "just an isochrone plus a parser". Pehle saboot do ke terrain se farq parta hai. "Upar" ke kai matlab ho sakte hain, jo abhi test nahi hua.

### 5. Vlog journey decoder aur place-name speech model

**Idea.** Vlogger ne kai jagahon ke naam liye. Sarak ki tarteeb dekh kar samjho ke kaun si jagah sahi hai. Speech model ko local naam sunna sikhao.

**Kyun dilchasp.** VIR-Bench mein transition (ek jagah se agli) sab se kamzor hissa hai, aur audio hatane par score 41.7 se 22.3 ho gaya ([VIR-Bench](https://arxiv.org/html/2509.19002v2)) [Parha]. Street-name study mein Whisper-Large ka aam error 14% tha, lekin sarkon ke naam par 27% ([study](https://arxiv.org/html/2602.12249v2)) [Parha].

**Evidence ke yeh unstudied hai.** "Vlog se itinerary" naya nahi, VIR-Bench Japan par kar chuka hai. Urdu/Pashto mein place-name speech study aur speech-plus-route decoder **[Na mila]**.

**Students ke liye kitna mumkin.** Technical tor par theek hai, data ke liye mushkil. 40-80 videos ka andaza hai, aur labelling lambi hai.

**Train karne wala model.** Fine-tuned Whisper-small, gazetteer keyword spotter, aur HMM decoder. HMM aisa tareeqa hai jo poori kahani dekh kar har qadam ka behtareen matlab chunta hai, jaise adhoora jumla baaqi jumlon se samajhna.

**Evaluation.** Place-name recall (bole gaye naam kitne pakde) aur transition edge F1. Tarteeb hata kar dekhein ke kitna farq parta hai.

**Risk.** **YouTube ki terms bina ijazat download aur scraping mana karti hain** ([YouTube](https://www.youtube.com/static?template=terms)) [Parha]. Sirf creator ki ijazat kaafi hai ya nahi, yeh saaf nahi. Vlogs edit hote hain, is liye tarteeb toot sakti hai. Pakistani qanoon ka sawal bhi hal nahi hua.

### Chhoti ideas: add-on ke tor par theek, main thesis ke liye nahi

| Idea | Saada matlab | Evidence | Model aur test | Feasibility aur risk | Faisla |
|---|---|---|---|---|---|
| Return-reachable orienteering | Trip aisi banao ke sarak band ho to wapsi ka raasta rahe. Orienteering: kam waqt mein behtareen jagahen chunna | Hazardous OP sirf nodes par hai ([HOP](https://onlinelibrary.wiley.com/doi/full/10.1002/net.22129)) [Snippet]. Survey ka road-condition hissa check nahi hua ([survey](https://arxiv.org/pdf/2512.16865)) | Khud model nahi. Replay mein stranding aur score dekhein | Darmiyana. Sab se khula daawa | Idea 1 ka agla qadam, waqt bache to |
| Guide voice-to-POI | Guide awaaz bheje, system record banaye | Tourism mein [Na mila]. Karamad precedent ([link](https://www.researchgate.net/publication/351419304_Karamad_A_Voice-based_Crowdsourcing_Platform_for_Underserved_Populations)) [Snippet] | Whisper-small, slot model. Random check se muqabla | Random bhi jeet sakta hai ([AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/5633)) [Snippet] | Idea 2 ka data engine |
| Tiny offline parser | Chhota model, bina internet | Quantized Roman Urdu [Na mila]. PocketLLM ([link](https://www.researchgate.net/publication/404533669_PocketLLM_A_Privacy-Preserving_Offline_AI_Assistant_with_On-Device_LLM_Inference_and_Retrieval-Augmented_Generation_on_Android)) [Snippet] | BiLSTM-CRF. F1, RAM, speed, sastay phones par | Aasan, novelty kam | Engineering chapter |
| Image geolocation test | Kya model Swat ki photo pehchanta hai | Pakistan ke numbers [Na mila] | CLIP par chhota head. Wadi accuracy | Team ki GPS photos. Contribution chhota | Side experiment |
| Riverside exposure | Dariya kinare risky waqt mein stop nahi | [Na mila]. Swat inquiry se motivation | Rule aur classifier | Gauge data nahi pata. Ghalat "safe" sab se bura | Sirf caution |
| Fair exposure, offline trip LLM, familiarity probe | Teen alag ideas | Pehle se kaam maujood hai | Na karein | Novelty kamzor, ya offline safety advice ka khatra | Chhor dein |

## Idea 1 ko chunein, lekin do hafte ke pilot ke baad

Sirf naya-pan dekhein to Idea 2 jeet-ta hai. Main Idea 1 is liye chunta hoon ke **is ka data team ke apne haath mein hai**. Guides, ethics board ya platform ki ijazat par poora project nahi rukta. University ki teen sharten bhi seedhi poori hoti hain. Product mein live advisory aur risk feature aata hai. Gap hazard replay hai. Self-built model road-status classifier aur closure-risk model hain. Usool bhi bacha rehta hai: LLM ka koi kirdar coordinates ya final trip mein nahi, risk seedha optimizer ko jata hai.

Ek farq saaf rakhein. Purana claim "mountain itinerary benchmark" hai. Naya claim yeh hona chahiye ke **asli hadson ko sirf us waqt ki maloomat se replay karna**. Agar yeh sirf benchmark mein ek column ban gaya, to naya gap nahi rahega.

Pehle do hafte ka pilot karein. Target 5-6 sarkon par closures ginein aur 300 texts label karein. Meri tajweez (yeh naapa hua usool nahi) hai ke kam az kam 30 alag closure events, aur 300 mein kappa theek aaye, tab aage barhein. Agar events kam hon, to closure model ko hata kar sirf replay aur text model rakhein. Agar text bhi kam mile, to Idea 3 par jayen, jo kisi bahar ke shakhs par nahi rukta. Idea 2 ki sirf ek halki shakal rakhein: koi bhi chhupi jagah insaan ki tasdeeq ke bina product mein na aaye.

| Waqt | Kaam |
|---|---|
| November 2026 | Haath se gap checks, 2512.16865 poora parhna, pilot |
| December se January | Labelling, is sardi ke closures live jama karna |
| February 2027 | Gold data freeze (label pakke, phir tabdeel nahi) |
| March | Text model, closure model, replay |
| April | Optimizer aur product mein jorna |
| May | Paper likhna, novelty dobara check karna |
| June 2027 | Thesis aur demo |

Yeh timeline meri tajweez hai. Publication ke liye regional conference ya workshop, jaise ISCRAM-type, haqeeqi lagti hai. Top journal is timeline par nahi. Yeh bhi meri raye hai, aur 2027 ki deadlines dekhi nahi gayin.

## Daawa likhne se pehle yeh checks haath se karein

Notes ne Scholar, Scopus, ACM aur IEEE direct nahi dekhe. Aur yeh field tez hai: Hanoi aur UTP-Bench pichhle teen mahine mein aaye. Har mahine arXiv dobara dekhein.

| Idea | Lazmi checks |
|---|---|
| Sab ke liye | Google Scholar, Scopus, ACM DL, Semantic Scholar par wohi search dohrayen. Date aur query note karein. Har [Snippet] wala paper khol kar parhein |
| Idea 1 | [Orienteering survey](https://arxiv.org/pdf/2512.16865) poora parhein, yeh sab se aham hai. ScienceDirect paper S131915782300160X dekhein, shayad yeh Urdu disaster tweets ka ho. ISCRAM proceedings, EJOR aur Tourism Management dekhein. Scholar par "backtest" aur "replay" tourist itinerary dhoondein. Confirm karein ke GFS barfbari 6 January 2022 ke liye milti hai. Murree aur Swat ki asal inquiry reports hasil karein |
| Idea 2 | RecSys, FAccT, COMPASS, ICTD dekhein. Terms: "location disclosure" tourism, "sensitive destination", "community consent" recommender, "geoprivacy" attractions. 403 wale do paper university library se kholein. Indian Himalaya aur Korean/Chinese kaam dekhein |
| Idea 3 | UrduFactQA ka [data](https://github.com/mbzuai-nlp/UrduFactCheck), KnowRecall ki languages, Pak3H aur SWORD parhein. GeoHaluBench ke shehron ki ginti camera-ready se milayein, kyun ke sources takrate hain. OSM mein Urdu naam gin kar dekhein |
| Idea 4 | 2512.14228 aur Guo 2008 ke citing papers. "travel time expression", "minutes away" geoparsing. Search-and-rescue location modelling. "Bhugol" naam ka paper notes ko nahi mila, source na ho to list se nikal dein |
| Idea 5 | VIR-Bench, VidTAG, CB-Whisper ke citing papers. Hindi vlog studies aur Chinese Douyin kaam. University legal office se likhit jawab |

Numbers bhi sambhal kar likhein. Murree mein 22 ya 23 aur gaariyon ke alag alag figures hain. Swat River 2025 mein 14 aur 18 dono milte hain, aur 18 ka doosra source chahiye.

Paper mein "first" kabhi na likhein. Check ke baad yeh wording use karein, aur databases aur date bharein: *"To our knowledge, based on searches of [databases, date], no published work evaluates tourist itinerary planning against replayed real hazard and closure events in mountain regions, or provides a road-status corpus in Urdu and Roman Urdu."* Yeh na likhein: "first hazard-aware orienteering", "first disaster replay routing", "first road-closure detection from text". Naam mein "hazardous orienteering" bhi na rakhein, yeh pehle se ek problem ka naam hai ([Springer](https://link.springer.com/article/10.1007/s10288-026-00625-2)) [Snippet].

## Conclusion

Notes ka sab se bara sabaq yeh hai ke **har ingredient pehle se publish ho chuka hai, naya sirf combination, zuban aur jagah hain.** Is liye jeet "hum pehle hain" kehne se nahi hogi. Jeet ek naape hue natije se hogi: kya model saada PMD rule se behtar hai, ya nahi. Dono jawab publish ho sakte hain, agar imtihan imaandari se bana ho.

Doosra sabaq product ke baare mein hai. "Chhupi jagah dhoondo" akela waada ab kaafi nahi. Ek zimmedar planner woh hai jo jaanta ho ke kab raasta band hai, aur kab jagah dikhani hi nahi. Pehli baat is project ka research hai. Doosri baat Unmapped ka agla bara sawal hai.
