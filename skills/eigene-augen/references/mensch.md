# Look like a person who plays (for everything that moves)

Made on 1.1.2027. The user saw at once that some weapons slide out of the hand. I had made films, sheets and fresh reviewers and nobody had noticed. Why: one picture every second, 300 pixels wide, and the question "does the attack look good?". A hand is then 8 pixels wide, and the eye follows the big effect.

**A person does three things I did not do:** they follow ONE thing with the eye through the whole movement, they know how the world works (a held thing does not slide), and they see every moment, not one per second.

## Order
1. **Numbers first.** What can be measured is measured on every frame, in all attacks: held things (`griff_alle.sh`), limbs inside the body (`glieder.sh`), idle time (`leerlauf.sh`), warning before the hit (`warnung.sh`). A game without such a checker gets one. An eye tires, a number does not.
2. **Film in the real game**, with the real camera and the real screen signs. The recorder of Studio stops after 30 s: film every half of a fight on its own. Every attack must be on a film; write the list and tick it.
3. **Three ways through every film** (`scripts/film_augen.py`):
   - `shown`: the overview, then every second enlarged. First ask: what would I, as a player, notice first?
   - `jumps`: where something pops, slips or flickers. Look at the worst ones enlarged (`sheet name=12.7-15.6@0.3,0.12,0.4,0.5`, FPS=10).
   - `pale` and `blind`: washed out, too dark, nothing moves.
4. **Follow one thing at a time.** Go through the sheet once for the right hand, once for the left, once for the feet, once for the head, once for the weapon, once for the player, once for the words. Seven quick ways find more than one long one.
5. **Ten pictures a second, 480 pixels wide, around the hand** for every moment in which something is taken, thrown, caught, swung or put away.
6. **Say aloud what happens, one sentence per attack**, as a child would: "He rams the fist into the deck, the mast shoots up, he catches it and throws it at me." If the sentence has a hole ("then he has the mast"), the picture has one as well.
7. **Fresh reviewer** with these lists, without my opinion. Afterwards I check every line in the picture.

## What a person notices (go through all of them)
**Hand and weapon:** Does the grip lie IN the fist, in every picture, also while swinging? Does the blade point where the blow goes? Do two hands really touch a two-handed thing? Where does the thing come from, where does it go (no popping in or out)? Does it fly to the hand, or does the hand go to it? Does it go through the body, the floor, the head?
**Body:** Do the feet stand still when they carry weight? Does he float or sink? Does an arm go through the chest? Does he look at the one he hits? Does he stand there like a statue while waiting?
**Hit:** Does the blow touch the place where the mark was? Effect, sound and hit in the same moment? Does the thing that hits me look as big as the area that hurts?
**Warning:** Can I see it on THIS floor (red on red, white on light tiles are invisible)? Early enough to react? Does one colour always mean the same?
**Light and colour:** Is he washed out (fur without hair, teeth and face one white)? Does he look like glass, because his light has the colour of the sky? Does he drown in the dark?
**Me:** Do I see my own figure all the time? Is a post, lantern or boss in front of the camera?
**Words:** Does a sign cover the face, another sign or the danger? Does it stay when the thing is over? Can I read it in the time it is there?
**Place:** Does a thing of the arena stand inside another? Is something cut off at the edge of the picture?
**Feeling:** Was I bored for more than three seconds? Did I know why I was hit? What did I want to do and could not?

## A suspicion is measured, not argued away
On 1.1.2027 I saw that the Baron looked like glass, read "Transparency = 0" and wrote "he is not see-through". Both were true, and the player still saw a glass ghost: his own lamps were the colour of the sky. **The code never proves that a picture is right.** Look for the cause in the running game: switch off one light, one effect, one layer after the other and put the pictures side by side. That also showed that the same lamps had bleached seven other bosses.

## The practice player can be wrong as well
When a bot loses, look at what it does (print place and direction) before changing the game. Here it trembled on one spot inside the giant; the attack was fair.
