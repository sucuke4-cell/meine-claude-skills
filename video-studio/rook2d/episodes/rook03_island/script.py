# Rook Survives – Episode 3: 60 Days Stranded on a Lighthouse Island
# (scene id, card, day_from, day_to, why-the-days-pass, lines, survival)
# survival = {'task': what Rook DOES to survive, 'tips': [(line index, 'SURVIVAL TIP card text')]}
# Humor: light (Claude's choice 2026-12-05) -> only small Pebble moments (a cat on an island full of water).
VOICE = 'bm_lewis'; SPEED = 0.88
SURVIVAL = True
S = [
("cold", "DAY 44", 44, 44, "cold open", [
"Day forty-four. Two in the morning. The storm has been screaming for three days.",
"Rook is asleep at the bottom of an old lighthouse. Then he hears it. A roar, coming from the sea.",
"A wave smashes the door open. Cold water pours in. His food. His blankets. His radio. And Pebble.",
"Water is rising fast. Where would you go?",
"But to understand how he got here, we have to go back. To day one."],
 {'task': 'react when the sea floods the camp', 'tips': []}),
("wreck", "DAY 1", 1, 1, "start", [
"Rook and Pebble are on a tiny ferry to the mainland, when the storm comes early.",
"The engine coughs. And dies. A wave hits the side. And the boat goes over.",
"The water is freezing. And cold water makes you gasp, and panic. The first minute is the most dangerous one.",
"So Rook does the smartest thing. Nothing. He leans back, spreads his arms, and floats. He lets the shock pass.",
"Then he swims. Slowly. Towards the only light he can see."],
 {'task': 'survive the cold water: float first, then swim', 'tips': [(3, 'COLD WATER? FLOAT ON YOUR BACK FIRST.')]}),
("shore", None, 1, 1, "same night", [
"He crawls onto black rocks. Pebble climbs out of the backpack, soaked and furious.",
"The light belongs to an old lighthouse. Gullrock Island. Nobody has lived here for twenty years.",
"The door is open. Inside it is dry, and out of the wind. Tonight, that's all that matters.",
"Stay in the lighthouse and wait for help... or explore the island in the dark? What would you do?"],
 {'task': 'get out of the wind and wet into shelter', 'tips': []}),
("water", "DAY 2", 2, 2, "next morning", [
"Morning. The storm is gone. And Rook is so thirsty, his head hurts.",
"Water everywhere. But every drop of it is salty. And seawater is a trap.",
"Your body needs even more water to get rid of all that salt. Drink it, and you get thirstier. Much thirstier.",
"So Rook stretches an old sail between the rocks, and puts every bucket he can find underneath.",
"That night, it rains. He throws the first water away, it only washes the salt off the sail. Then the buckets fill up.",
"Pebble finds the only dry spot on the island. Right in the middle of the sail."],
 {'task': 'catch rain water, never drink seawater', 'tips': [(2, 'NEVER DRINK SEAWATER. IT MAKES YOU THIRSTIER.')]}),
("food", "DAY 3", 3, 3, "next day", [
"Day three. In the storeroom, Rook finds old supplies. Thirty cans of beans and peaches.",
"Half a can a day. That's sixty days, if nothing goes wrong.",
"But the sea is full of food. He bends a nail into a hook, and ties it to a fishing line.",
"Two hours later... a fish. He cooks it until the meat is white, and falls apart. Raw fish can carry worms and germs.",
"Pebble supervises. Very closely."],
 {'task': 'ration cans, catch and cook fish', 'tips': [(3, 'COOK FISH ALL THE WAY THROUGH.')]}),
("sun", "DAY 4", 4, 4, "next day", [
"Day four is sunny. So Rook works outside all day. No hat. No shade. Just the wind, and the sea.",
"The wind keeps him cool. So he doesn't notice what the sun is doing to him.",
"By evening, his skin is burning red. His head is pounding. He feels sick.",
"Sunburn pulls water out of your body. And the sea reflects the sun, so you burn even faster.",
"From now on, he works in the morning and the evening. And at noon, he stays in the shade."],
 {'task': 'learn to avoid sunburn and heat', 'tips': [(3, 'SUNBURN DRIES YOU OUT. COVER UP.')]}),
("routine", "DAY 5", 5, 14, "routine montage, every morning", [
"So Rook builds a routine. Every morning, he checks the buckets.",
"Every noon, he sits in the shade and fixes the fishing line.",
"Every evening, he scratches a line on the lighthouse wall. Day eight. Day ten. Day fourteen.",
"A routine sounds boring. But it keeps panic away, and it keeps you doing the things that keep you alive.",
"Pebble has a routine too. Every time a wave comes in, Pebble runs away. Every single time."],
 {'task': 'keep a daily routine against panic', 'tips': [(3, 'A ROUTINE KEEPS PANIC AWAY.')]}),
("signal", "DAY 15", 15, 15, "next day", [
"Day fifteen. A ship. Far out on the horizon.",
"Rook is ready. On the beach he lights a fire, and throws wet seaweed on it. Thick white smoke rises into the sky.",
"Smoke can be seen by day. Fire can be seen at night. But never light it inside, and never near your shelter.",
"The ship keeps going. It doesn't stop. And then it's gone."],
 {'task': 'signal a ship with smoke', 'tips': [(2, 'SMOKE BY DAY. FIRE BY NIGHT.')]}),
("lamp", None, 16, 16, "same night", [
"That night, Rook can't sleep. And then, the room gets brighter.",
"High above him, the big lamp of the lighthouse turns on. By itself. The lamp that has been dead for twenty years.",
"Rook climbs the stairs. One hundred and twelve steps. His heart is pounding.",
"The lamp room is empty. But on the glass, there's a note. In handwriting he has seen before.",
"It says: The ferry comes when the lamp turns green. Day forty-five.",
"The same writer as in Hollow Street, and in the frozen mall. Who is it? And how did they get here?"],
 {'task': 'investigate the light, find the clue', 'tips': []}),
("cut", "DAY 20", 17, 20, "countdown days", [
"Twenty-nine days left. Rook keeps fishing on the rocks every day.",
"On day twenty, he slips. A sharp rock cuts deep into his foot.",
"Out here, a small cut can become a big problem. Dirt and seawater can make it infected.",
"So he rinses it with clean rain water, and covers it with a clean cloth. Every day he checks it. Red, hot, or swollen means trouble.",
"Pebble is the nurse. A very bad nurse."],
 {'task': 'clean and cover a wound, watch for infection', 'tips': [(3, 'CLEAN A CUT. KEEP IT COVERED.')]}),
("tide", "DAY 26", 21, 26, "days pass, next scene", [
"Day twenty-six. The tide is low, and a long sandbar appears. Rook walks out to look for crabs.",
"He doesn't watch the water. And the sea comes back. Fast. From both sides.",
"On flat sand, the tide can come in faster than you can walk. And it comes back twice a day.",
"He runs. Water to his knees. Then to his waist. He makes it to the rocks, just in time.",
"From now on, he marks the high water line every day. And he never goes out without knowing when the sea comes back."],
 {'task': 'learn the tides, mark the water line', 'tips': [(2, 'KNOW THE TIDES. WATER COMES BACK FAST.')]}),
("countdown", "DAY 27", 27, 43, "countdown montage", [
"The days get colder. The storms get longer. Day thirty. Day thirty-five. Day forty.",
"The cans are going down. The last battery is weak.",
"Only five days until the lamp turns green. Rook counts every single one."],
 {'task': 'ration supplies until the deadline', 'tips': []}),
("flood", "DAY 44", 44, 44, "back to the cold open", [
"Day forty-four. Two in the morning. The wave.",
"Water rushes through the door. Rook doesn't run outside. Outside is the sea.",
"He grabs Pebble, the radio and the last cans... and runs up. Up the stairs. All one hundred and twelve.",
"In a flood, go up, not out. Moving water is stronger than it looks. Even knee-deep water can knock you over.",
"From the lamp room, he watches the sea swallow the island."],
 {'task': 'escape the flood by going up', 'tips': [(3, 'IN A FLOOD, GO UP. NOT OUT.')]}),
("deadline", "DAY 45", 45, 45, "deadline day", [
"Day forty-five. The storm is over. And at sunset, the lamp clicks on. Green.",
"Rook waits on the rocks. He waits all night.",
"No ferry. No light on the sea. Nothing.",
"Was the note a lie? Keep waiting... or do something about it? What would you do?"],
 {'task': 'wait for the promised ferry', 'tips': []}),
("radio", "DAY 46", 46, 46, "next morning", [
"Rook doesn't wait. He takes apart the old radio, and connects it to the big battery that powers the lamp.",
"It crackles. Then a voice. A fisherman on the mainland.",
"The voice says: We see your light. But the sea is too rough. Fourteen days. Can you hold on?",
"Fourteen days. Rook looks at Pebble. Pebble is asleep on the radio."],
 {'task': 'fix the radio, call for help', 'tips': []}),
("wait", "DAY 47", 47, 59, "countdown montage", [
"Fourteen more days. Rook keeps his routine. Day fifty. Day fifty-five.",
"And every night, he leaves a fish on the top step, next to the lamp.",
"Every morning, the fish is gone."],
 {'task': 'keep the routine, share food with the stranger', 'tips': []}),
("rescue", "DAY 60", 60, 60, "countdown ends", [
"Day sixty. A horn. A red fishing boat is coming around the rocks.",
"Rook and Pebble are going home. Pebble is not happy about the boat.",
"But before he leaves, Rook climbs the stairs one last time.",
"Today, the fish is still there. And there is a new note on the glass.",
"It says: You keep following my lights. Good. Next time, I will need YOU."],
 {'task': 'leave safely, find the last clue', 'tips': []}),
("tease", None, 60, 60, "ending", [
"Rook survived sixty days on a rock in the sea, with a sail, a nail, a fishing line... and a cat.",
"Float first. Never drink seawater. Cook your fish. Cover up. Know the tides. Go up, not out.",
"Which tip would have saved YOU? Tell me in the comments. And subscribe, to survive with Rook."],
 {'task': 'recap the tips', 'tips': []}),
]
