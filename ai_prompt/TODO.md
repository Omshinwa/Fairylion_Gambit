# TODO

What's left to do. `SPECS.md` (in this folder) has the full design of the game: read it first.

## WHO START?

By default, white always start, but during deployment they cannot see the black army (there's some fog hiding the opposing army).
There's a second mode (triggered by the RADAR room, or some TACTIC cards), where the black army composition is revealed, in this case, black starts.
There's a skill 'initiative'. if black is supposed to start first, then if white has a piece with 'initiative'


## MOOD DIALOGs
- Write the coffee scenes of the lounge: `l_coffee_<id>_<id>`, ids in alphabetical order. None is written yet.
- Give each character their own lines when they leave the group (`l_pilot_desert` in `src/MSG/SCRIPT/pilot_lines.rpy`). For now everyone uses the same placeholder lines.

## STORY
- suzaku's talk with lelouch. It must set the flag: `$ done_flag['oncePerRun'].add('suzaku_trusts_lelouch')`.
- nunnally's scripted mission, to learn to drive a Ghost with cc, or a Cannon with china:
  1. A conversation where she convinces lelouch.
  2. Put nunnally in the classroom with cc or china. This works even if the teacher hasn't learned all their skills.
  3. Put nunnally in a robot with an extra seat, with the same teacher, to finalize it. She learns the skill, and a scripted dialogue plays.

## The ship

- Some rare days have no battle, so everyone gets a chance to rest and use the ship's facilities.
- The ship's UI: a full-screen cutaway of the hull. Every room has its place on the two decks, dark with its BUILD button until it's built, and together they fill both decks (`ship_room_places` in `src/ship.rpy`); a room's "+" extends it, after a question. The RADAR is in the compartment under the antenna (no seat, it does nothing yet, but it lights the radar on top). The hull, each room, an empty room and the lit radar have their picture (`images/ship/`, made with ChatGPT).
- The radar: it does nothing yet. The idea: it shows the enemy composition of the next fight.

## Tactic cards

- In game, call them TACTIC CARDS .
- For now, a pilot unlocks their tarot skill when they have learned all their skills (in the final game it should be tied to the story).
- More cards: only the Fool, the Magician and the Empress exist (`src/TAROT.rpy`).

## Robots

- New upgrades:
 - Allow repainting the robot.
  - Bitcoin miner: when this robot doesn't fight, +2 money.
  - Extra seat: the robot holds 2 pilots. Every robot can get it (see Seats in SPECS).
- Show the upgrades in the robot's info panel during battles. For now they only show in the CHESSMEN tab of the RESERVE.
Currently the UI doesnt show when there's several seats for the robots, that should be shown

### Difficulty

At the beginning of a run, the player can choose difficulty modifiers, like Kaycee's Mod in Inscryption. For example:
- The AI is stronger.
- The player has a 10-minute timer for each game.
- The player has a 5-minute timer for each game.
- The player gains less money per battle.
- The tarot deck is smaller.
- The enemy army can include non-standard chess units (cannon, ghost).

Each modifier adds to a score. For flavor, the score sets the world's population: in a very easy game the Middle Kingdom has only 1,000 people, and in the hardest it has 65 million. The ending then says something like "You saved 1,000 people!" It's only flavor, a way to show the difficulty multiplier.

Only allow the modifiers if the player has finished the story mode at least once. The only starting modifier is the AI difficulty.