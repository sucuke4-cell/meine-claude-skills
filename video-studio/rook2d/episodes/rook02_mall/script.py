# Rook Survives – Episode 2: 60 Days Trapped in a Frozen Shopping Mall
# (scene id, card, day_from, day_to, why-the-days-pass, lines, survival)
# survival = {'task': what Rook DOES to survive, 'tips': [(line index, 'SURVIVAL TIP card text')]}
# Humor: light (user 2026-12-01) -> only small Pebble moments.
VOICE = 'bm_lewis'; SPEED = 0.88
SURVIVAL = True
S = [
("cold", "DAY 38", 38, 38, "cold open", [
"Day thirty-eight. Minus twenty-two degrees outside.",
"Five weeks inside a frozen shopping mall. Then, at three in the morning... a crack. Right above his head.",
"The glass roof is breaking. And under it is everything he has. His camp. His blankets. And Pebble.",
"He has seconds. What would you grab first?",
"But to understand how he got here, we have to go back. To day one."],
 {'task': 'grab what matters when the roof breaks', 'tips': []}),
("arrival", "DAY 1", 1, 1, "start", [
"The worst winter in a hundred years. Rook and Pebble are still outside when the blizzard hits.",
"The only light nearby is the Brightwater Mall. Rook runs inside, just before it closes.",
"Then the power dies. And the steel shutters crash down behind him. All of them.",
"No signal. No staff. Just Rook, a cat, and three floors of empty shops."],
 {'task': 'get out of the blizzard into shelter', 'tips': []}),
("night1", None, 1, 1, "same night", [
"That first night, Rook makes his first mistake. He lies down on the cold stone floor.",
"Within an hour, he's shaking. The floor pulls heat out of his body much faster than the air does.",
"So he drags flat boxes out of a shoe shop and builds a bed. Three layers of cardboard.",
"It works. He's warmer. Pebble thinks so too... and takes the warmest spot."],
 {'task': 'insulate from the floor with cardboard', 'tips': [(1, 'THE FLOOR STEALS YOUR HEAT. INSULATE BELOW YOU FIRST.')]}),
("exits", "DAY 2", 2, 2, "next morning", [
"In the morning, Rook checks every exit. Buried. Blocked. Frozen shut.",
"So he grabs a shovel from the hardware store and digs at the main doors. For three hours.",
"That night, he can't stop shivering. His shirt is soaked with sweat. And wet clothes lose their warmth.",
"From now on, he works slowly, and opens his jacket before he gets hot.",
"Keep digging... or save your strength? What would you do?"],
 {'task': 'check exits, dig, learn not to sweat', 'tips': [(3, "DON'T SWEAT IN THE COLD. WET MEANS COLD.")]}),
("food", "DAY 3", 3, 3, "next day", [
"Rook saves his strength, and looks for food. The food court is freezing cold. And that's good news: the whole mall is now a giant freezer. Nothing goes bad.",
"Forty cans of soup, crackers, and a mountain of cereal. If he's careful, enough for two months.",
"Water is the problem. The pipes are frozen solid.",
"Snow is everywhere. But eating snow is a trap. It cools you from the inside, and burns energy you need to stay warm.",
"And only white snow, Pebble. Only white snow."],
 {'task': 'find food, ration it, solve water', 'tips': [(3, 'NEVER EAT SNOW. MELT IT FIRST.')]}),
("water", None, 3, 4, "next day", [
"So Rook climbs to the roof. He fills black trash bags with snow, and lays them on the glass.",
"Black soaks up sunlight. Even at minus fifteen, the snow inside slowly melts.",
"In the cold, you lose water with every breath you can see. He needs about two litres a day, and keeps a bottle inside his jacket so it won't freeze.",
"By day four, he has six full bottles."],
 {'task': 'melt snow with black bags in the sun', 'tips': []}),
("camp", "DAY 5", 5, 5, "next day", [
"Day five. Minus four degrees inside. A huge room is impossible to heat. So Rook makes his world smaller.",
"He sets up a tent inside the camping store, and throws blankets over it. A room, inside a room, inside a mall.",
"From the clothes shop, he takes wool socks, a wool hat, and three thin layers instead of one thick one. Layers trap warm air.",
"Pebble gets a sweater too. From the doll shop. She is not happy about it."],
 {'task': 'build a small warm shelter, dress in wool layers', 'tips': [(1, 'SMALL SPACE = WARM SPACE.'), (2, "WOOL STAYS WARM WHEN WET. COTTON DOESN'T.")]}),
("heater", "DAY 6", 6, 6, "next day", [
"On day six, Rook finds something amazing in the hardware store. A gas heater.",
"His frozen fingers are already on the switch. And then he stops. He remembers what his grandma always told him.",
"Anything that burns fuel makes carbon monoxide. You can't see it or smell it. In a closed tent, you fall asleep... and never wake up.",
"Rook carries the heater back out. Would you have turned it on?"],
 {'task': 'refuse to burn fuel inside the tent', 'tips': [(2, 'NEVER BURN FUEL INDOORS. CARBON MONOXIDE IS INVISIBLE.')]}),
("routine", "DAY 7", 7, 14, "routine montage, every day", [
"So Rook builds a routine.",
"Every morning: snow bags on the roof. Every noon: two hundred steps, to keep his blood moving. Every evening: one can of soup, with a little for Pebble.",
"And every night, a new line on the wall. Day eight. Day ten. Day fourteen.",
"Some days, he dances just to stay warm. Pebble watches. She does not approve."],
 {'task': 'daily routine: water, movement, rationing, tally', 'tips': [(1, 'A ROUTINE KEEPS PANIC AWAY.')]}),
("signal", "DAY 15", 15, 15, "next day", [
"Day fifteen. Rook lays dark red banners on the white roof. Three huge letters. S. O. S.",
"Then he blows a whistle. Three times. He waits. Three times again.",
"Three of anything, fires, whistles, flashes, means help, almost everywhere in the world."],
 {'task': 'make an SOS sign and a 3-whistle signal', 'tips': [(2, 'THREE OF ANYTHING MEANS HELP.')]}),
("candles", None, 15, 15, "same night", [
"Nobody answers. But that night, on the third floor, next to the closed cinema... a light turns on.",
"Candles. Someone else is in the mall.",
"Rook doesn't wait. He grabs his flashlight and climbs the frozen escalator. Right now.",
"The candles are still warm. But nobody is there.",
"Only a note, in handwriting Rook has seen before. In Hollow Street.",
"It says: Help comes when the river ice breaks. Day forty. Stay warm."],
 {'task': 'react at once, check who is there', 'tips': []}),
("saving", "DAY 16", 16, 25, "countdown days, every day", [
"From now on, Rook counts. Twenty-four days to go.",
"Only twelve batteries left. So he lives with the sun: up at first light, asleep when it gets dark.",
"Day eighteen. Day twenty-one. The cold gets worse.",
"One morning, his fingertips are white, hard, and numb. Frostbite.",
"Rubbing frozen skin damages it even more. So he tucks his hands under his arms, and warms them slowly."],
 {'task': 'save batteries, live with daylight, treat frostbite', 'tips': [(4, 'FROSTBITE: WARM SLOWLY. NEVER RUB.')]}),
("injury", "DAY 26", 26, 26, "next day", [
"Day twenty-six. On the icy roof, Rook slips, and lands on broken glass.",
"His hand is bleeding. Badly.",
"He presses a clean cloth onto the cut. Hard. And he doesn't let go for ten whole minutes.",
"Then he rinses it with clean water, and wraps it tight. Pebble stays by his side all night."],
 {'task': 'stop bleeding with pressure, clean and wrap', 'tips': [(2, 'PRESS HARD ON A CUT TO STOP BLEEDING.')]}),
("countdown", "DAY 27", 27, 37, "countdown montage", [
"The days crawl by. Day twenty-nine. Day thirty-two.",
"Inside the mall, the thermometer falls to minus eleven.",
"On day thirty-five, the last battery dies.",
"Now there is only the sun, the snow... and the countdown. Five days. Four. Three."],
 {'task': 'keep the routine through the coldest days', 'tips': []}),
("roof", "DAY 38", 38, 38, "countdown continues", [
"And that brings us back to day thirty-eight. Three in the morning.",
"The glass roof gives way, and snow pours down onto the camping store.",
"Rook grabs Pebble and his backpack. Not the blankets. There's no time.",
"His tent is gone. His clothes are wet. The wind blows straight in. Rook doesn't wait for morning. He moves right now, into the only room without windows. The cinema.",
"There, he swaps his wet clothes for dry ones from his backpack. Wind and wet clothes steal heat faster than anything."],
 {'task': 'escape wind, swap wet clothes for dry', 'tips': [(4, 'GET OUT OF WIND AND WET CLOTHES.')]}),
("hypo", "DAY 39", 39, 39, "next day", [
"Day thirty-nine. Rook is shivering so hard his teeth hurt.",
"Then, slowly, the shivering stops. And he feels... almost warm.",
"That is the most dangerous moment of all. When the shivering stops, the body is running out of fight.",
"Pebble seems to know. She climbs onto his chest, curls up, and stays there all night. A small heater that never runs out."],
 {'task': 'recognise hypothermia, share body heat', 'tips': [(2, "WHEN SHIVERING STOPS, IT'S SERIOUS."), (3, 'SHARE BODY HEAT.')]}),
("deadline", "DAY 40", 40, 40, "countdown ends", [
"Day forty. A deep boom rolls across the city. The river ice is breaking.",
"Rook waits in the cinema. Morning. Noon. Evening.",
"Nobody comes.",
"Was the note a lie? Keep waiting in the dark... or go up to the broken roof, into the wind, and try one last time? What would you do?"],
 {'task': 'decide: wait or signal', 'tips': []}),
("mirror", "DAY 41", 41, 41, "next morning", [
"At first light, Rook climbs to the roof, with one small thing from the camping store. A signal mirror.",
"Then he hears it. A helicopter. Far away, over the river.",
"He aims the mirror between two fingers, and flashes the sunlight at it. Again and again.",
"A mirror flash can be seen from many kilometres away.",
"The helicopter turns. It's coming."],
 {'task': 'signal a helicopter with a mirror', 'tips': [(3, 'A MIRROR FLASH CAN BE SEEN FOR MILES.')]}),
("drop", None, 41, 41, "same day", [
"But the roof is too weak to land on. So they drop a box, on a little parachute.",
"Inside: food, batteries, a warm sleeping bag, and a radio.",
"A voice crackles: Roads are closed. The storm isn't over. We can reach you in nineteen days. Can you hold on?",
"Rook looks at Pebble. Pebble is already sitting inside the box.",
],
 {'task': 'get supplies and a rescue date', 'tips': []}),
("wait", "DAY 42", 42, 59, "countdown montage", [
"Nineteen more days. Rook keeps his routine. Day forty-five. Day fifty. Day fifty-five.",
"And every night, he leaves half a can of soup on the third floor, next to the candles.",
"Every morning, the can is empty."],
 {'task': 'keep the routine, share food with the stranger', 'tips': []}),
("rescue", "DAY 60", 60, 60, "countdown ends", [
"Day sixty. Rook wakes up to an engine. A huge snow plough is digging straight through the main doors.",
"Sunlight floods the mall. Real, warm sunlight.",
"But before he leaves, Rook runs up to the third floor one last time.",
"Today, the can is untouched. The candles are cold. And there is a new note.",
"It says: You learned faster than I did. See you at the next one."],
 {'task': 'leave safely, find the last clue', 'tips': []}),
("tease", None, 60, 60, "ending", [
"Rook survived sixty days of ice with cardboard, trash bags, a mirror... and a cat.",
"Floor first. Don't sweat. Never eat snow. Stay small. Wear wool. No fire inside. Three means help.",
"Which tip would have saved YOU? Tell me in the comments. And subscribe, to survive with Rook."],
 {'task': 'recap the tips', 'tips': []}),
]
