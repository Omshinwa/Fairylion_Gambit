This is the Ren'Py folder of a chess game I'm making: a story-based RPG with fights very similar to chess.
Think of a Fire Emblem campaign, but with chess gameplay.
The pieces are huge robots called CHESSMEN. The characters pilot those robots, which move like chess pieces.


Put the code for each system in its own .rpy files so it can easily be black-boxed.

Use my scripting system to make the characters appear on screen and talk. Design the maps and win conditions, and tweak or change the AI if needed. Render images yourself if you need to. Use as much as the CDS (Creator-Defined Statement) now allows.

Ask me questions if you're unsure about some designs. Fill in this file whenever appropriate.

The names I use for the characters are their ids. `PILOTS.csv` lists most of the characters with their id, their name, and how I worked out their skills.

# Countries

The game is about a war conflict. The names of the countries are kept vague in game, and the player can change them (see custom_names.rpy).

THE HOLY EMPIRE: the bad guys. Similar to Russia and China. Since the new regime, they follows an extreme Darwinism where everyone is forced to fight. Lelouch had to fight his sister (nunnally) in some cruel training.
THE MIDDLE KINGDOM: in the past, they and the Holy Empire were a single country. It became independent after the country collapsed into the Holy Empire. They are similar to Taiwan or Ukraine. They are the protagonist faction.
THE UNITED NATIONS: a faraway ally of the Middle Kingdom. They are similar to the US and Europe: they help the Middle Kingdom indirectly, but never interfere directly for fear of a nuclear war with the Holy Empire. They could have dark skin.
THE MILLENIUM DYNASTY: a country with a rich history. They help the Middle Kingdom more directly, and they have the Cannon piece (from xiangqi, Chinese chess). In general they are very Asian-coded.

`world_map.webp` (in this folder) gives an idea of the world map. The big red country is the Holy Empire. The small white country is the Middle Kingdom.

# Story

The story progresses through maps with objectives that the player must complete. It is very inspired from Code Geass (the names also are oftem inherited from them when suitable)

The first tutorial maps are a flashback to 3 years ago. We play the Prince of THE MIDDLE KINGDOM, who escapes the country. His servant, jagen, dies for it. We are also introduced to stanley, a commander of the HOLY EMPIRE, and abel, someone working for jagen. Eventually the Prince (`young_suzaku`) and abel escape. 3 years later, the Prince is `suzaku`, a separate character in `PILOTS.csv`: when we meet them again, it's abel and suzaku.

The rest of the maps are described in the sheet 'levels' in ../fairylion.numbers and coded in game/maps

# Characters

Each character possibly has unique rules that affect their relationships (especially Trust), which discussions and character development can unlock or change. Read the sheet 'characters' in ../fairylion.numbers for more details

# Gameplay

One battle = one day: it's the basic unit of time. Some rare days have no battle, so everyone gets a chance to rest or use the ship's facilities.

## World map
Displayed between battles, this is how the player macro plays the game (chess is micro part) like wargames.
There's several menus accessible in the worldmap:

RESERVE: list the pilots you have, their health and relationships, trigger conversations. You can also see your CHESSMEN, grouped by class (X2 when there are 2 of a class), and each class's upgrades.

SHIP: Unlocked after chapter 1. more details below

PREPARATION: design predeployment formations for your team. for 6-wide and 8-wide maps. There are 20 formations, 5 on a page (4 pages): the first 10 are 8 wide (a 6-wide map leaves out their edge columns), the last 10 are 6 wide; each remembers the exact robots and who sits in them. The FORMATION button opens them, here and in the deployment, to LOAD, SAVE or RENAME one (`src/formations.rpy`).
Choose the cards you will use from your tactic cards (gained from tarot skills). You order the tarot by preferences from the one you want the most to the least. Unlocked with the ship, after map 1-4.

They click on the next dot for the next scripted fight.

## Deployment

Deployment is the step right before a battle starts, where the player makes their last adjustments. Once the world map is unlocked, the player can arrange their army. They prepare the 16 squares available to them, choosing where the robots are placed and who pilots them. They can quick-load a formation if it has the same width as the board, then adjust it by hand for that board. The king must start in the middle of the back row (e1 for White on an 8x8 board). The Middle Kingdom is always white.
In story mode, the deployment has the same top buttons as the PREPARATION menu: FORMATIONS in the middle, WORLDMAP in the top right corner. WORLDMAP shows the world map, without a new day; the battle can wait. Its flag then brings back the same deployment (board, robots and pilots as they were), without replaying the map's talk.

From map 1-0 on, every battle board is 6 or 8 wide.

Pawns: the roguelite has unlimited pawns. In story mode they're limited to the PAWN robots the player owns.

## The ship

Improving your technology tree, economy, getting passive buffs, etc.
The ship's UI is a big hollow ship with empty spaces where the player builds and extends rooms.
New ressource: TEC, they allow you to develop the ship, such as building new rooms.

Robots with the RESEARCH LAB upgrade generate TEC points on the days they don't fight (see Robots).

Keep the macro play pleasant: planning each day shouldn't be tedious.

There's also a hangar that stores the robots, and it must be upgraded to hold more robots.

### Rooms

Rooms are places in the ship where the player puts pilots to spend a day. Pilots in a room can't take part in fights that day. Each room has a specific effect.

- Heavy gravity room: +2 XP, but they don't rest.
- Training room: +1 XP, and they also rest.
- Rest room: +2 HP instead of +1. If it's big enough for 2 pilots and 2 pilots are in it, they take a break together (sometimes show a small dialogue of the two sharing a coffee) which build affinity.
- Healing tank: restores all HP. Upgrade from Rest Room?
- Classroom: must have 2 pilots. One pilot must have learned all their skills: they become the mentor and transfer all their XP to the second pilot, the student for that day.

- Radar room: the player can preview the enemy composition of the next fight from the world map. It works by itself once built, with no pilot needed. Passive upgrade.

# Pilots

Each character can pilot certain robots. Each has a HEALTH, shown as HP (`hp` in the code, `max_health` in `PILOTS.csv`). It decreases by 1 every time they are captured in battle. Every pilot who doesn't fight rests by default and gets +1 HP, like in roguelike mode (`pilot.rest()` in `src/roguelike.rpy`).
After each won battle, the rewards screen gives +1 EXP to every pilot who fought, rests the others (or gives their ship room's effect), and gives +2 EXP to the pilot(s) of the piece that made the checkmate (the winning move). In story mode it starts at map 1-0 (not during the tutorial maps 0-x) and shows once per day, on the world map right before the new day (`l_new_day`): a day can have several battles (map 1-0 has two), everyone who fought in one of them gets the +1 EXP, and the last battle's checkmate gets the +2. See `src/battle_rewards.rpy`.

## Pilot screen

The pilot screen (`s_character_info` in `src/PILOT_screen.rpy`) has three tabs:

- STATS (`s_pilot_tab_stats`): HP, experience, value, LOYALTY (for example "5 (Average)", only the name in roguelite), the loyalty passive, the robot row, and the icons of the other learned skills.
- SKILLS (`s_pilot_tab_skills`): the learned skills with what each one does, and the skills to learn.
- RELATIONSHIPS (`s_pilot_relationships` in `src/affinity.rpy`, story mode only): the pilot's row of the affinity table, their affinity with every other pilot in TEAM, colored like the loyalty levels. With Lelouch it's Trust. The whole table is in the RESERVE of the world map.

## Permadeath

Characters can die if they lose all their health. Then, when they should talk, the Ren'Py engine skips them (I set up a special condition in the Character arguments).

- `DEAD_OR_DESERT` (in `src/game_manager.rpy`): the list of characters who died or left the group. A character in this list doesn't talk anymore: their Character condition `canTalk()` returns False.
- `IN_FLASHBACK` (in `src/CONSTANTS.rpy`): set it to True during flashbacks. Then `canTalk()` ignores `DEAD_OR_DESERT`, so dead or departed characters still talk.

## Trust and affinity

Each character has an affinity with every other character. Lelouch's affinity with a character is their Trust: how much the character trusts Lelouch and their faction. Otherwise, affinity is a number that increases:

- +1 with each other for all pilots who fought on a won day (given with the day's EXP, from map 1-0 on).
- +3 more for two pilots who sat in the same CHESSMAN (a robot with an extra seat).
- +3 with each other for all pilots in the same room of the ship.
- Story mode only: roguelite mode has no affinity.

- When 2 characters have high enough affinity, a social discussion is triggered, like in Fire Emblem or Persona.
- Queen: a pilot with `drive_q` can drive a Queen alone. Otherwise, 2 pilots with high affinity can drive a Queen together: one who can drive the Rook and one who can drive a minor piece. Keep `drive_q` working, since roguelike mode uses it.
- A tab displays every character and their current affinity with the others.

Since Trust is lelouch's affinity, it follows the same rules: it goes up when a pilot fights alongside lelouch or shares a room with him. Some characters also have unique Trust rules (see Characters).

### Loyalty

Trust sets a loyalty level, and each level has its own color and effect.

Small hearts show the HP a pilot won't risk: they can only be deployed with more HP than that. Pilots with 1 max HP can't be deployed if their Trust is too low. Show each level's effect in the pilot stats menu as a passive, so the player remembers it. The STATS tab also shows an emoji after LOYALTY, from Grey to Red: 💀 🤢 😐 🙂 😄 (`LOYALTY_EMOJI` in `src/loyalty.rpy`).

| Trust | Color | Effect |
|---|---|---|
| 20 or more | Red | +2 HP per rest instead of +1. |
| 10 to 19 | Blue | Normal. |
| 0 to 9 | Green | Default. Won't fight if they could die: 1 small heart, so they need 2 HP to be deployed. |
| -10 to -1 | Yellow | Only fights with full health: every heart is small except the last one. |
| below -10 | Grey | Same as Yellow, and 50% chance to leave the group at the start of each day. |

In roguelite mode, every pilot is locked at Blue.

Lelouch has his own Trust (`lelouch.trust`), and his loyalty follows the same table as everyone else's: his hearts, STATS tab and RESERVE show it the same way. At Grey he can leave too: he has his own scene (`l_lelouch_desert` in `src/MSG/SCRIPT/pilot_lines.rpy`), then it's a game over (`l_game_over` in `src/game_manager.rpy`: DEFEAT, then back to the start of the last battle, like a lost battle). He goes first, so if he leaves, the other deserters don't get their talk.

A character who leaves goes into `DEAD_OR_DESERT`. Before they leave, a short conversation plays (2 or 3 lines) where the pilot tells lelouch why they're leaving.

## Skills

Each pilot has skills (see `PILOTS.csv` and `src/PILOT_SKILLS.rpy`): driving skills (which robots they can pilot), setup skills like Castle or Initiative, and one-time skills like HP Up.

### Tactic cards

Tactic cards are themed on tarot cards. In game, call them TACTIC CARDS so it's explicit that they change the battle.

When a character progresses in the story, they gain a tarot skill that unlocks their tarot card. For example, lelouch is the Magician: he makes his plans reality.

During a battle, the player can play tactic cards. Each card has an effect that totally changes the rules of chess for 1 move. For example, the Fool: skip your turn.

The player has a limited deck: in the PREPARATION menu, they choose which tactic cards they can use in a battle (for example, only 3 different cards).

## Robots

In story mode, the player gets their first robots in map 1-2: lelouch's convoy (1 KING, 1 ROOK, 1 PAWN) and the hangar's BISHOP and PAWN (`maps/map_1_2.rpy`). From map 1-2 on, the written maps use a deployment too (`story_map_setup`). `ROBOTS` keeps every robot the player owns; robots destroyed in battle stay in it. The KING is the one placed in the middle of the back row; Lelouch usually drives it, but any pilot who can drive a King can take his place. The generator gives no free robots in story mode (only in the roguelite). To get more, the player buys them from the United Nations.

On the world map, the player clicks the UN or the Dynasty country to buy more robots and robot upgrades with money. The upgrades mostly reward keeping robots out of battle when you can. Robots of a class are all the same: an upgrade belongs to the class, so an upgrade bought for the PAWNS upgrades every PAWN, the ones bought later too.

- Bitcoin miner: when this robot doesn't fight, +2 money.
- Research lab: when this robot doesn't fight, +2 TECH at the new day.
- Allow repainting the robot.
- Extra seat: the robot holds 2 pilots. Every robot can get this upgrade. Only the first pilot drives it (except for Queens, where both pilots are drivers, see Trust and affinity), so the second pilot's main use is gaining affinity with the first. The second pilot is a passenger: their skills don't affect the robot. A passenger alone stays in the robot, but the robot can't move. A robot with a free seat can also RESCUE a stray pilot by moving onto them.

### Difficulty

At the beginning of a run, the player can choose difficulty modifiers, like Kaycee's Mod in Inscryption. For example:
- The AI is stronger.
- The player has a 10-minute timer for each game.
- The player has a 5-minute timer for each game.
- The player gains less money per battle.
- The tarot deck is smaller.
- The enemy army can include non-standard chess units (cannon, ghost).

Each modifier adds to a score. For flavor, the score sets the world's population: in a very easy game the Middle Kingdom has only 100 people, and in the hardest it has 65 million. The ending then says something like "You saved 100 people!" It's only flavor, a way to show the difficulty multiplier.

Only allow the modifiers if the player has finished the story mode at least once. The only starting modifier is the AI difficulty.


## ignore

those are notes i scrambled for now, dont take that section into account

### team preview or fog of war?

team preview
* there's skills that allows knights and pawns to move first
* player has to spend time manually deploying each robot
* could have variety of board sizes
* white by default play second
fog of war
* there's skills that allows knights and pawns to do one extra move at the beginning?
* player doesnt have to manually construct the formation everytime, they could have presaved them
* board sizes fixed to 6 or 8 horizontally
* white plays first like usual