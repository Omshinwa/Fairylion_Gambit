# MAP 1-3 (draft): on the road to the Prince.
# The team crossed the bay to the Holy Empire's coast and rests in an abandoned outpost; lelouch tells kallen
# the Prince hides in an oasis further inland, on no map.
# oghi's men catch up with them at the gates of the royal castle: a fight with a deployment (story_map_setup).
# Win: checkmate their KING. Lose: lelouch's KING is checkmated.
# The next map is 1-4 (the ruins of the royal castle).

label l_map_1_3:
    stop music
    call l_black_scene_change
    show bg barracks:
        xysize (1.0, 1.0)
    with dissolve
    "An abandoned outpost, on the coast of [name('the Holy Empire')]."

    show kallen at left
    show lelouch at right
    kallen "Alright. We picked up your sister, your engineer and your mercenary."
    kallen "And now we're in [name('the Holy Empire')]. Where is the Prince?"
    lelouch "Here. There's an oasis in the desert, further inland. It's on no map."
    kallen "The Prince... hiding in the enemy's land?"
    lelouch "Which is why nobody looks for him there."
    kallen "..."
    kallen "If you're lying to me..."
    lelouch "You'll have your answer in two days."
    hide kallen
    hide lelouch
    with dissolve

    show scientist at left
    show mercenary at right
    scientist "Hold still. I want to measure how much the BISHOP shakes when you laugh."
    mercenary "Being measured costs extra, doc."
    scientist "I'll pay you in data."
    mercenary "Data doesn't buy dinner."
    hide scientist
    hide mercenary
    with dissolve

    show nunnally at left
    show kallen at right
    nunnally "[kallen()]... Thank you for protecting my brother."
    kallen "Protecting him? He's the one giving the orders."
    nunnally "He gives orders when he's scared. He just never shows it."
    kallen "Scared? Him?"
    nunnally "Please don't tell him I said that."
    hide nunnally
    hide kallen
    with dissolve

    play sound 'sound/board/tank.wav'
    show kaworu at left
    kaworu "[kallen()]! CHESSMEN on the road. They're coming this way!"
    show kallen at right
    kallen "At this hour? Everyone up!"
    hide kaworu
    hide kallen
    with dissolve

    # the fight: at the gates of the royal castle
    show black onlayer screens with dissolve
    scene
    show bg castle_gates:
        xysize (1.0, 1.0)
    if g.difficulty == 'easy':
        $ story_map_setup('l_map_1_3', "3kr1/6/6/6/6/6 w - - 0 1", bg='castle_gates', bg_board='grass')
    else:
        $ story_map_setup('l_map_1_3', "1n1kr1/6/6/6/6/6 w - - 0 1", bg='castle_gates', bg_board='grass')
    $ game.custom_objective = _("Checkmate the enemy KING.")
    show screen s_battlefield(chess)
    hide black onlayer screens with dissolve

    show soldier_kingdom at right
    soldier_kingdom "Found you, Lion. [oghi()] sends his regards."
    show kallen at left
    kallen "[oghi()]'s dogs again? Doesn't he have the guts to come himself?"
    soldier_kingdom "He's busy. Selling the Middle Kingdom takes time."
    kallen "You...!"
    hide kallen
    show lelouch at left
    lelouch "They want to stop us before we reach the Prince."
    lelouch "Good. It means he's still worth something to them."
    lelouch "Choose your CHESSMEN. We break through and keep moving."
    hide lelouch
    hide soldier_kingdom
    with dissolve
    jump l_preparation

label l_map_1_3_endTurn:
    if not get('r') and not_done('1', 'onceEveryFight'): # their ROOK was destroyed
        soldier_kingdom "Our ROOK is down! Who are these people?!"
    return

label l_map_1_3_Lost:
    lelouch "So close to the Prince... Again. We do it again."
    return

label l_map_1_3_Win:
    show soldier_kingdom at right
    soldier_kingdom "Fall back! Fall back!"
    show kallen at left
    kallen "And tell [oghi()] the Lion is coming for him next!"
    hide soldier_kingdom
    hide kallen
    with dissolve

    show lelouch at left
    lelouch "Save your anger, [kallen()]. The Prince first."
    show kaworu at right
    kaworu "The royal castle is right there..."
    lelouch "And the Prince is beyond it. The road won't get any easier from here."
    hide kaworu
    show mercenary at right
    mercenary "Harder roads, higher rates. I like this job."
    return
