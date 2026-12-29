"""Original bilingual editorial catalogue. Each numbered scene has two recorded phrases.
Tamil scripts use naturally spoken Tamil with recognizable Tanglish words in Tamil script.
No external recordings, copyrighted characters, music, or reference-video material.
"""
TOPICS = [
("boat", "Why Does a Heavy Ship Float?", "இவ்ளோ கனமான கப்பல் எப்படி மிதக்குது?", 
[
"Imagine seeing this giant ship at the harbor.|It is made of heavy metal, but somehow it floats!",
"Drop a solid metal block into the water, and it sinks.|Wait a second! Why doesn't the giant ship sink too?",
"Let's peek inside the ship and look at its hollow shape.|Much of that enormous space contains air, not solid metal.",
"Watch carefully as the bottom of the ship moves into the water.|The water moves aside and pushes upward against the ship.",
"When that upward push balances the weight, the ship floats.|Load more cargo aboard, and see how it sits deeper.",
"Mystery solved! It is the hollow shape and the water's upward push.|Even a huge ship can float, thanks to a force called buoyancy!"
],[
"இந்த பெரிய ஷிப்பைப் பாருங்க!|இவ்ளோ வெயிட் இருந்தும் எப்படி மிதக்குது?",
"ஒரு சின்ன மெட்டல் கட்டி தண்ணீரில் மூழ்குது.|ஆனா பெரிய ஷிப் ஏன் மூழ்கல?",
"ஷிப்புக்குள்ள நிறைய காலி இடம் இருக்கு.|அந்த இடத்துல காத்து இருக்கு.",
"ஷிப் இறங்கும்போது தண்ணீர் விலகுறதை பாருங்க.|தண்ணீர் அதை மேல நோக்கி தள்ளுது.",
"அந்த தள்ளும் விசை வெயிட்டை சமன் செய்யுது.|சரக்கு ஏத்தினா கொஞ்சம் கீழ இறங்கும்.",
"இதுதான் சீக்ரெட், ஷேப், காத்து, தண்ணீரோட விசை.|அதனாலதான் பெரிய ஷிப் கூட மிதக்குது!"
]),
("gears", "How Do Gears Make Things Move?", "கியர் எப்படி வேல செய்யுது?",
[
"Can one turning wheel make another wheel move?|Watch these two strange wheels closely.",
"See all those little teeth on their edges?|The teeth fit into one another.",
"When the first gear turns clockwise, the neighbor turns backward.|Each tooth pushes the next one along.",
"The little gear turns faster than the big gear.|Count how many times the small wheel spins.",
"That is why we use gears in machines.|They can change speed and turning force.",
"From toys to clocks, gears work as a team.|Now you know what makes them turn!"
],[
"ஒரு வீல் மட்டும் சுத்துனா பக்கத்துல இருக்கிற இன்னொரு வீல் சுத்துமா?|இந்த ரெண்டு வீலையும் கவனமா பாருங்க, ஒரு சின்ன மேஜிக் நடக்கப் போகுது.",
"வீலோட ஓரத்துல நிறைய சின்ன சின்ன பற்கள் இருக்கே, தெரியுதா?|அந்தப் பற்கள் ஒண்ணுக்குள்ள ஒண்ணு கரெக்டா பொருந்துது.",
"இப்போ முதல் கியர் இந்தப் பக்கமா சுத்த ஆரம்பிக்குது.|அதோ பாருங்க, அடுத்த கியர் எதிர் பக்கமா சுத்துது.",
"இப்போ ரெண்டு கியரோட ஸ்பீடையும் பாருங்க, சின்னது சீக்கிரமா சுத்துது.|பெரிய கியர் அதைவிட கொஞ்சம் மெதுவா சுத்துது, கவனிச்சீங்களா?",
"இந்த ஐடியாவைத்தான் நம்ம மெஷின்கள்ல கியர் வச்சு யூஸ் பண்றோம்.|சுத்துற ஸ்பீடையும் சுத்த வைக்கிற விசையையும் இப்படி மாத்த முடியும்.",
"நம்ம டாய்ஸ், கடிகாரம், சைக்கிள் எல்லாத்துலயும் கியர் இருக்கலாம்.|இப்போ இந்த சின்ன பற்கள் எவ்ளோ பெரிய வேல செய்யுதுனு புரிஞ்சுதா?"
]),
("shadow", "Why Does Your Shadow Change Size?", "நம்ம நிழல் ஏன் நீளமா ஆகுது?",
[
"Ever seen your shadow grow super long?|It looks like it has a mind of its own!",
"Light travels in straight lines.|This little tower blocks the light behind it.",
"When the sun is low, the light hits sideways.|The shadow stretches across the ground.",
"Now watch the sun climb high in the sky.|The shadow gets much shorter.",
"The tower never changed its height.|Only the direction of the light changed!",
"Morning and evening shadows are usually longer.|You just solved the mystery of moving shadows."
],[
"உங்க நிழல் திடீர்னு நீளமா ஆனதை பார்த்திருக்கீங்களா?|ஏதோ மேஜிக் மாதிரி இருக்குல்ல?",
"வெளிச்சம் நேரா பயணம் செய்யும்.|இந்த டவர் வெளிச்சத்தை மறைக்குது.",
"சூரியன் கீழ இருக்கும்போது வெளிச்சம் சாய்வா படும்.|அதனால நிழல் ரொம்ப நீளமா இருக்கும்.",
"இப்போ சூரியன் மேல போறதை பாருங்க.|நிழல் ஷார்ட்டா ஆயிடுச்சு!",
"டவரோட ஹைட் மாறவே இல்ல.|வெளிச்சம் வர்ற ஆங்கிள் மட்டும் மாறுது.",
"காலையிலும் சாயங்காலமும் நிழல் நீளமா இருக்கும்.|இப்போ இந்த மேஜிக்கோட சீக்ரெட் தெரிஞ்சாச்சு!"
]),
("bridge", "How Can a Bridge Hold Heavy Vehicles?", "பாலம் இவ்ளோ வெயிட்டை எப்படி தாங்குது?",
[
"How can a bridge carry so many heavy vehicles?|Let's look underneath the road!",
"A bridge needs a strong path for the load.|The road deck passes weight into its supports.",
"These pillars carry the weight down to the ground.|The ground must be strong enough too.",
"An arch gives us another clever shape.|It sends forces along the curve toward the ends.",
"Watch the little trucks cross the deck.|The supports share their weight with the ground.",
"That's why engineers design each bridge carefully.|It isn't magic, it's a clever structure!"
],[
"ஒரு பாலம் இவ்ளோ வண்டிகளோட வெயிட்டை தாங்குமா?|ரோட்டுக்கு கீழ என்ன இருக்குனு பார்ப்போம்.",
"பாலத்துக்கு ஸ்ட்ராங்கான சப்போர்ட் வேணும்.|ரோட்டோட வெயிட் கீழ இருக்கிற சப்போர்ட்டுக்கு போகுது.",
"இந்த தூண்கள் வெயிட்டை தரைக்கு கொண்டு போகுது.|அந்த தரையும் பலமா இருக்கணும்.",
"வளைஞ்ச ஆர்ச் ஷேப் இன்னொரு நல்ல ஐடியா.|விசையை வளைவு வழியா ஓரங்களுக்கு அனுப்புது.",
"இந்த சின்ன லாரிகள் பாலத்தைக் கடக்குது பாருங்க.|சப்போர்ட்ஸ் வெயிட்டை பகிர்ந்து தரைக்கு அனுப்புது.",
"அதனாலதான் இன்ஜினியர்ஸ் கவனமா டிசைன் பண்றாங்க.|இது மேஜிக் இல்ல, ஸ்மார்ட் ஸ்ட்ரக்சர்!"
]),
("rain", "How Does Water Become Rain?", "தண்ணீர் எப்படி மழை ஆகுது?",
[
"Have you wondered where rain comes from?|The journey starts right here in the sea.",
"The sun warms the water.|Some water changes into invisible water vapor.",
"Warm moist air rises above the ground.|Up high, cooler air helps tiny drops form.",
"Many tiny drops gather together into clouds.|Wind can carry those clouds far away.",
"When the drops grow big enough, they fall.|That's the rain we see from the window!",
"Water flows back through rivers and soil.|The water cycle can start all over again."
],[
"மழை எங்கிருந்து வருதுனு யோசிச்சிருக்கீங்களா?|இந்த ஜர்னி கடல்ல தான் ஆரம்பிக்குது.",
"சூரிய வெளிச்சம் தண்ணீரை சூடாக்குது.|கொஞ்சம் தண்ணீர் கண்ணுக்குத் தெரியாத ஆவியா மாறுது.",
"ஈரமான சூடான காத்து மேல போகுது.|மேல குளிர்ச்சியால சின்ன துளிகள் உருவாகுது.",
"நிறைய சின்ன துளிகள் சேர்ந்து மேகம் ஆகுது.|காத்து அந்த மேகத்தை தூரத்துக்கு கொண்டு போகும்.",
"துளிகள் பெருசானதும் கீழ விழ ஆரம்பிக்கும்.|அதுதான் ஜன்னல் வழியா பார்க்கிற மழை!",
"தண்ணீர் ஆறு வழியா திரும்ப கடலுக்கு போகுது.|இந்த வாட்டர் சைக்கிள் மறுபடியும் ஆரம்பிக்கும்."
]),
("plant", "What Happens Under a Seed?", "விதைக்கு கீழ என்ன நடக்குது?",
[
"What's hiding underneath this tiny seed?|It has a surprising journey ahead.",
"The seed takes in water from the soil.|A tiny root begins to grow downward.",
"The root reaches into the moist soil.|It helps the plant take in water and minerals.",
"A little shoot pushes upward toward the light.|Its first leaves begin to open.",
"With light, leaves make food for the plant.|The roots keep bringing water from below.",
"Every big plant started small like this.|Growing is a wonderful teamwork of roots and leaves!"
],[
"இந்த சின்ன விதைக்கு உள்ள என்ன இருக்குனு தெரியுமா?|இதுக்கு ஒரு செம்ம ஜர்னி இருக்கு.",
"விதை மண்ணிலிருந்து தண்ணீரை எடுத்துக்குது.|ஒரு சின்ன வேர் கீழே வளர ஆரம்பிக்குது.",
"அந்த வேர் ஈரமான மண்ணுக்குள்ள போகுது.|தண்ணீரும் மினரல்ஸும் எடுக்க உதவுது.",
"சின்ன தண்டு வெளிச்சம் இருக்கிற பக்கம் முளைக்குது.|முதல் இலைகள் திறக்க ஆரம்பிக்குது.",
"வெளிச்சத்தை யூஸ் பண்ணி இலைகள் உணவு தயாரிக்குது.|வேர் கீழே இருந்து தண்ணீர் அனுப்புது.",
"பெரிய செடி கூட சின்னதா தான் ஆரம்பிச்சது.|வேரும் இலையும் சேர்ந்து டீம் வொர்க் செய்யுது!"
]),
("magnet","Why Do Magnets Pull Some Things?","மேக்னெட் எப்படி இரும்பை இழுக்குது?",
[
"Can something pull an object without touching it?|Watch the magnet and those metal pieces.",
"A magnet makes an invisible magnetic field.|Some materials, like iron, respond strongly to it.",
"Move the magnet closer to these iron pieces.|They slide toward the magnet before touching.",
"But watch the same magnet near a wooden block.|It doesn't pull the wood like the iron.",
"Two opposite magnetic poles attract each other.|Matching poles push away from one another.",
"Magnets are selective, not magical sticky things.|Now you know why some objects move and others don't!"
],[
"தொடாமலேயே ஒரு பொருளை இழுக்க முடியுமா?|மேக்னெட்டையும் இந்த இரும்பு துண்டுகளையும் பாருங்க.",
"மேக்னெட்டை சுற்றி கண்ணுக்குத் தெரியாத விசைப்புலம் இருக்கு.|இரும்பு மாதிரி சில பொருட்கள் அதுக்கு ரெஸ்பாண்ட் பண்ணும்.",
"மேக்னெட்டை கொஞ்சம் பக்கத்துல கொண்டு வருவோம்.|தொடறதுக்கு முன்னாடியே இரும்பு நகருது பாருங்க.",
"அதே மேக்னெட்டை மரக்கட்டை பக்கத்துல வைப்போம்.|இரும்பு மாதிரி மரத்தை இழுக்கலையே.",
"எதிர் மேக்னெட் முனைகள் ஒண்ணையொண்ணு இழுக்கும்.|ஒரே மாதிரி முனைகள் விலகி போகும்.",
"மேக்னெட் எல்லாத்தையும் இழுக்காது, அதுதான் சீக்ரெட்.|சில பொருட்கள் மட்டும் ஏன் நகருதுனு தெரிஞ்சாச்சு!"
]),
("orbit","Why Does the Moon Look Different?","நிலா ஏன் தினமும் வேற மாதிரி தெரியுது?",
[
"Some nights the moon looks round and bright.|Other nights we see only a thin shape.",
"The moon itself stays round, like a ball.|The sun lights one half of it.",
"As the moon travels around Earth, it changes position.|We see different amounts of that lit half.",
"Here we see a small bright slice.|Later, more of its lit half faces us.",
"At full moon, the side facing Earth looks bright.|Then the bright part we see becomes smaller again.",
"The moon isn't growing or shrinking.|Its changing position makes those beautiful moon phases!"
],[
"சில நாள் நிலா ஃபுல்லா வட்டமா தெரியுது.|சில நாள் சின்ன ஸ்லைஸ் மாதிரி தெரியுது.",
"நிலா எப்பவும் உருண்டை ஷேப் தான்.|சூரிய வெளிச்சம் அதோட ஒரு பாதி மேல படுது.",
"நிலா பூமியை சுற்றி போகும்போது இடம் மாறுது.|வெளிச்சம் பட்ட பகுதி நமக்கு வேற மாதிரி தெரியுது.",
"இங்க கொஞ்சம் வெளிச்சம் பட்ட பகுதி தெரியுது.|அப்புறம் இன்னும் அதிகமா தெரிய ஆரம்பிக்கும்.",
"பௌர்ணமியில பூமி பக்கம் இருப்பது பிரைட்டா தெரியும்.|அப்புறம் தெரிஞ்ச பகுதி கொஞ்சம் குறையும்.",
"நிலா பெருசாவும் இல்ல, சின்னதாவும் இல்ல.|இடம் மாறுறதாலதான் நிலாவோட ஷேப் மாறின மாதிரி தெரியுது!"
]),
("wheel","Why Are Wheels So Useful?","வீல் இருந்தா ஏன் ஈஸியா நகருது?",
[
"Try to imagine moving a heavy box.|Dragging it along the ground can feel difficult.",
"The bottom of the box rubs against the floor.|That rubbing can slow it down.",
"Now put the same load on a cart with wheels.|The wheels roll instead of dragging along.",
"Watch each wheel turn around its axle.|The axle helps the wheel spin while carrying the load.",
"Rolling usually wastes less energy than dragging.|That's why carts move so much more easily.",
"From suitcases to bicycles, wheels help us move.|A simple round shape is a brilliant invention!"
],[
"ஒரு பெரிய பெட்டியை நகர்த்தணும்னு நினைச்சு பாருங்க.|தரையோட சேர்த்து இழுக்கிறது கஷ்டமா இருக்கும்.",
"பெட்டியோட கீழ் பக்கம் தரையில உரசுது.|அதனால அது ஸ்லோவா நகரும்.",
"அதே பெட்டியை வீல் இருக்கிற கார்ட்டுல வைப்போம்.|இப்போ இழுக்காம வீல் உருண்டு போகுது.",
"வீல் ஒரு ஆக்சிலை சுற்றி சுத்துது பாருங்க.|அது வெயிட்டை தாங்கிக்கிட்டே சுத்த உதவுது.",
"இழுக்கிறதை விட உருளும்போது சக்தி குறைவா வீணாகும்.|அதனால கார்ட் ரொம்ப ஈஸியா நகரும்.",
"சூட்கேஸ் முதல் சைக்கிள் வரை வீல் இருக்குது.|இந்த சிம்பிள் வட்ட ஷேப் ஒரு செம்ம கண்டுபிடிப்பு!"
]),
("wind","How Does Wind Turn a Windmill?","காத்து எப்படி காத்தாடியை சுத்த வைக்குது?",
[
"How can invisible wind turn this huge wheel?|Look at the blades of the windmill.",
"Moving air pushes against the angled blades.|The shape of each blade makes it turn.",
"When the air is still, the blades almost stop.|When the wind blows again, they pick up speed.",
"The spinning blades rotate a shaft inside the tower.|That shaft can drive a generator.",
"The generator changes some moving energy into electricity.|Cables carry electricity away from the windmill.",
"The wind doesn't need to be touched or trapped.|Its motion can help us make useful energy!"
],[
"கண்ணுக்குத் தெரியாத காத்து இந்த வீலை எப்படி சுத்த வைக்குது?|இந்த பிளேட்ஸை பாருங்க.",
"நகருற காத்து சாய்வான பிளேட்ஸ் மேல படுது.|அதோட ஷேப் சுத்துறதுக்கு உதவுது.",
"காத்து இல்லன்னா பிளேட்ஸ் கிட்டத்தட்ட நின்னுடும்.|காத்து வந்ததும் ஸ்பீட் கூடும்.",
"சுத்துற பிளேட்ஸ் உள்ள இருக்கிற ஷாஃப்ட்டை சுத்த வைக்கும்.|அந்த ஷாஃப்ட் ஜெனரேட்டரை இயக்கலாம்.",
"ஜெனரேட்டர் கொஞ்சம் இயக்க சக்தியை கரண்ட்டா மாத்துது.|கேபிள் வழியா அந்த கரண்ட் வெளிய போகுது.",
"காத்தை பிடிச்சு வைக்க வேண்டியதில்ல.|அதோட இயக்கத்திலிருந்தே பயனுள்ள எனர்ஜி கிடைக்கும்!"
]),
("lever","How Can a Seesaw Lift a Load?","சீசா எப்படி வெயிட்டை தூக்குது?",
[
"Could a small weight lift a bigger weight?|This balancing beam can show us how.",
"The beam rests on a point called a fulcrum.|Each side can turn around that point.",
"Put the heavier weight close to the fulcrum.|Put a smaller weight farther away.",
"See how the longer side has a bigger turning effect?|Distance from the fulcrum matters!",
"This is why a lever can help lift a load.|The push travels farther, but can be easier.",
"Seesaws and many simple tools use levers.|You just discovered the power of distance!"
],[
"சின்ன வெயிட் பெரிய வெயிட்டை தூக்க முடியுமா?|இந்த பேலன்ஸ் கம்பியை பாருங்க.",
"கம்பி ஒரு பாயிண்ட் மேல தாங்கி நிற்குது.|ரெண்டு பக்கமும் அந்த பாயிண்ட்டை சுற்றி நகரும்.",
"பெரிய வெயிட்டை நடுவுக்கு பக்கத்துல வைப்போம்.|சின்ன வெயிட்டை ரொம்ப தள்ளி வைப்போம்.",
"நீளமான பக்கம் அதிகமா சுத்துற விசை கொடுக்குது பாருங்க.|நடுவிலிருந்து இருக்கிற தூரம் ரொம்ப முக்கியம்.",
"அதனால லீவர் வெயிட்டை தூக்க உதவுது.|தள்ளுற பக்கம் அதிக தூரம் நகரும், ஆனா ஈஸியா இருக்கும்.",
"சீசாவிலும் நிறைய டூல்ஸ்லயும் லீவர் இருக்கு.|தூரத்தோட பவர் என்னனு இப்போ தெரிஞ்சாச்சு!"
]),
("sound","How Does Sound Travel to Your Ears?","சத்தம் எப்படி நம்ம காதுக்கு வருது?",
[
"When a drum makes a sound, what actually moves?|Watch its surface in slow motion.",
"The drum skin moves in and out very quickly.|This movement is called vibration.",
"The vibrating surface pushes nearby air particles.|Those particles pass the movement to their neighbors.",
"The sound wave travels through the air.|The air itself does not fly all the way across.",
"At your ear, the wave makes the eardrum vibrate.|Your brain helps you recognize the sound.",
"That's the journey from a moving drum to a sound.|Tiny vibrations can carry a big message!"
],[
"டிரம்ல சத்தம் வரும்போது என்ன நகருதுனு தெரியுமா?|அதோட மேல்பக்கம் ஸ்லோ மோஷன்ல பாருங்க.",
"டிரம் மேல இருக்கிற தோல் வேகமா முன்னும் பின்னும் நகருது.|இதுக்குப் பேரு வைப்ரேஷன்.",
"அந்த வைப்ரேஷன் பக்கத்துல இருக்கிற காத்தை தள்ளுது.|அது அடுத்தடுத்த துகள்களுக்கு இயக்கத்தை அனுப்புது.",
"சவுண்ட் வேவ் காத்து வழியா பயணம் செய்யுது.|காத்து முழுசா அங்க போக வேண்டியதில்ல.",
"காதுக்கு வந்ததும் உள்ள இருக்கிற சவ்வு அதிருது.|மூளை அந்த சத்தத்தை புரிஞ்சுக்க உதவுது.",
"டிரம்மிலிருந்து காது வரை இதுதான் சத்தத்தோட ஜர்னி.|சின்ன வைப்ரேஷன் பெரிய மெசேஜ் கொண்டு போகுது!"
]),
]
