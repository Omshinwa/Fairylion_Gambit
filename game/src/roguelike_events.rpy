label l_shop_rogue:
    show screen s_shop_rogue
    play audio 'sound/rogue/shop.wav'
    # this is so while the screen is displayed, we cant progress in the label until its hidden away
    label .loop:
    if renpy.get_screen('s_shop_rogue'):
        call screen s_pauseScreen(False)
        jump .loop
    return

screen s_shop_rogue():
    zorder 2
    modal True
    default value = {'n':3, 'b':3, 'r':5, 'q':9}

    dismiss:
        action Hide(None)

    fixed:
        at transform:
            on show:
                ypos -1.0
                easein 0.5 ypos 0
            on hide:
                ypos 0
                easeout 0.5 ypos -1.0

        add 'shop_bg' nearest True xysize(1.0, 1.0)
        text _("SHOP")  color "#ff0" font 'Lithops-Regular.otf'  xalign 0.5 ypos 70 size 200
        vbox:
            spacing 30
            xalign 0.5
            ypos 300
            hbox:
                spacing 50
                button at t_interactive:
                    action Call('l_buy_robot', 'undo', 1)
                    sensitive g.money>0
                    vbox:
                        # frame:
                        fixed:
                            xysize (200,200)  
                            add f"undo icon": 
                                blur 10 matrixcolor BrightnessMatrix(-1) alpha 0.5 xysize (170,170) align 0.8,0.8
                            add f"undo icon" xysize (150,150) align 0.5,0.5
                            text "{k=-10}2x" style 'style_3d_big_txt' align -0.3,0.8 size 70

                        # text _("COST {size=+20}1") style 'style_3d_txt' xalign 0.5
                        text _("COST {size=+20}1") style 'style_3d_txt' xalign 0.5

                for piece in ['n', 'b', 'r', 'q']:
                    button at t_interactive:
                        sensitive g.money>=value[piece]
                        action Call('l_buy_robot', piece, value[piece])
                        vbox:
                            # frame:
                            fixed:
                                xysize (200,200)  
                                add f"white {c.FEN_TO_PIECE[piece]} merida":
                                    blur 10 matrixcolor BrightnessMatrix(-1) zoom 1.1 alpha 0.5 align 0.5,0.5
                                add f"white {c.FEN_TO_PIECE[piece]} merida"

                            text _("COST {size=+20}[value[piece]]") style 'style_3d_txt' xalign 0.5
            null
            null
            text _("IN STOCK:") style 'style_3d_txt' xalign 0.5
            vpgrid:
                xalign 0.5
                cols 10
                for piece in ROBOTS:
                    add f"white {c.FEN_TO_PIECE[piece.fen]} merida" matrixcolor BrightnessMatrix(0.2) xysize (80,80)  

        button at t_interactive:
            action Hide(None)
            xysize(520,160)
            align 1.0,1.0
    
label l_buy_robot(piece, price):
    play audio 'sound/rogue/ghost.wav'
    if piece == 'undo':
        $ g.items['undo'] += 2
    else:
        $ ROBOTS.append(Robot_Piece(piece,color=chess.player))
    $ g.money -= price
    return

#       ::: :::::::::  :::::::::: ::::::::::: :::       ::: :::::::::: :::::::::: ::::    ::: 
#      :+:  :+:    :+: :+:            :+:     :+:       :+: :+:        :+:        :+:+:   :+: 
#     +:+   +:+    +:+ +:+            +:+     +:+       +:+ +:+        +:+        :+:+:+  +:+ 
#    +#+    +#++:++#+  +#++:++#       +#+     +#+  +:+  +#+ +#++:++#   +#++:++#   +#+ +:+ +#+ 
#   +#+     +#+    +#+ +#+            +#+     +#+ +#+#+ +#+ +#+        +#+        +#+  +#+#+# 
#  #+#      #+#    #+# #+#            #+#      #+#+# #+#+#  #+#        #+#        #+#   #+#+# 
# ###       #########  ##########     ###       ###   ###   ########## ########## ###    #### 
screen s_result_screen():
    default state = 0
    default original_xp = {pilot:pilot.xp for pilot in TEAM}
    default original_health = {pilot:pilot.health for pilot in TEAM}

    fixed:
        if state >= 4:
            at transform:
                ease 0.5 xpos -600
        else:
            at transform:
                ease 0.5 xpos 0
        use s_result_screen_mini(True, state, original_xp)

    fixed:
        if state >= 4:
            at transform:
                ease 0.5 xpos 600
        else:
            at transform:
                ease 0.5 xpos 0
        use s_result_screen_mini(False, state, original_health, original_xp)

    if rogue: # also shown after story battles (src/battle_rewards.rpy), which have no shop
        use s_shop_coin()

# Over this many pilots on a side (BATTLE or RESERVE), the cards don't show the names: 16 fit in 6 rows of 3.
define RESULT_NAMED_CARDS = 12
define RESULT_CARD_HEIGHT = 240 # 4 rows of named cards fit
define RESULT_CARD_HEIGHT_NAMELESS = 175 # 6 rows
define RESULT_FACE_HEIGHT_NAMELESS = 80 # instead of 100, so the ship rooms' cards (3 lines under the face) fit in 175

screen s_result_screen_mini(battle=True, state=None, original=None, original_xp=None):
    layer 'master'
    default team_length = len(TEAM) # so we dont display any new recruit in this screen
    $ side_pilots = [pilot for pilot in TEAM[:team_length] if pilot.deployed == battle]
    $ named = len(side_pilots) <= RESULT_NAMED_CARDS
    frame:
        style 'empty'
        if battle:
            background "#311" #g.colors['magenta']
        else:
            background "#113"
        xysize(0.5,1.0)
        if not battle:
            xpos 0.5

        if state < 4:
            button:
                # add "#fff"
                action IncrementScreenVariable('state', 1), Return()
        fixed:
            vpgrid:
                align (0.5, 0.5)
                cols 3
                for pilot in side_pilots:
                    button at t_interactive:
                        sensitive pilot.health
                        if state>=2:
                            # in a new context: Call would end the pause of l_battle_rewards and advance it
                            action Function(renpy.call_in_new_context, 'l_character_info', pilot)
                        else:
                            action IncrementScreenVariable('state', 1), Return()
                        xysize (300, RESULT_CARD_HEIGHT if named else RESULT_CARD_HEIGHT_NAMELESS)
                        vbox:
                            if named:
                                text pilot.name.upper() style 'style_big_white_text'
                            $ face_height = 100 if named else RESULT_FACE_HEIGHT_NAMELESS
                            fixed: # face
                                xysize 280, face_height
                                add (pilot.img_side_eyes() if named else pilot.img_side_eyes(280 / face_height)):
                                    xysize 280, face_height
                                    if pilot.health == 1:
                                        at t_low_health
                                hbox:
                                    align 1.0,1.0
                                    for i in pilot._heart_display():
                                        fixed:
                                            xysize 40,30
                                            if i == '*':
                                                text '❤️' size 30
                                                at transform:
                                                    matrixcolor ColorizeMatrix("#aaa","#aaa")
                                            else:
                                                text '❤️' size 30
                                                at transform:
                                                    matrixcolor ColorizeMatrix('#ffa','#ffa')
                                        # fixed:
                                        #     xysize 35,50
                                        #     # if i == '*':
                                        #     #     at transform:
                                        #     #         matrixcolor ColorizeMatrix("#000","#666")
                                        #     #     add "heart small" yalign 0.5
                                        #     # else:
                                        #     #     at transform:
                                        #     #         matrixcolor ColorizeMatrix("#a00","#f00")
                                        #     #     add "heart small" yalign 0.5
                                

                            fixed:
                                # add "#ff02"
                                xalign 0.5
                                xysize(300,140)
                                ypos 5
                                if battle:
                                    vbox:
                                        if pilot in original and original[pilot] == pilot.xp:
                                            text _("EXP: [original[pilot]]") xalign 0.0 style 'style_big_white_text'
                                        else:
                                            text _("EXP: [pilot.xp]") xalign 0.0 style 'style_big_white_text' color '#ffa'

                                            if state>=1:
                                                text _("> deployed:  +1") ypos -10 xalign 0.0 font "fonts/Compagnon-Medium.otf" style 'style_big_white_text' size 30 at t_emphazise_text
                                            if state>=3 and pilot in rewards_checkmate: # see src/battle_rewards.rpy
                                                text _("> checkmate: +2") ypos -20  xalign 0.0 font "fonts/Compagnon-Medium.otf" style 'style_big_white_text' size 30 at t_emphazise_text
                                elif ship_room_of(pilot) is not None: # spent the day in a ship room (src/ship.rpy)
                                    use s_result_room_gains(pilot, ship_room_of(pilot), state, original, original_xp)
                                else:
                                    vbox:
                                        if pilot in original and original[pilot] == pilot.health:
                                            text _("HP: [original[pilot]]/[pilot.max_health]") xalign 0.0 style 'style_big_white_text'
                                        else:
                                            text _("HP: [pilot.health]/[pilot.max_health]") xalign 0.0 style 'style_big_white_text' color '#ffa'

                                            if state>=1:
                                                $ rest_gain = pilot.rest_gain() # Red loyalty and the Rest skill add to it
                                                if 'rest' in pilot.skills['once']:
                                                    text _("> xtra rest: +[rest_gain]") ypos -10  xalign 0.0 font "fonts/Compagnon-Medium.otf"  style 'style_big_white_text' size 30 at t_emphazise_text
                                                else:
                                                    text _("> rested:    +[rest_gain]") ypos -10  xalign 0.0 font "fonts/Compagnon-Medium.otf"  style 'style_big_white_text' size 30 at t_emphazise_text
        
        if state >= 4:
            button:
                action SetScreenVariable('state', 3)

transform t_emphazise_text:
    xzoom 1.5
    ease .5  xzoom 1


#       ::: :::::::::  :::::::::: ::::::::  :::::::::  :::    ::: ::::::::::: ::::::::::: 
#      :+:  :+:    :+: :+:       :+:    :+: :+:    :+: :+:    :+:     :+:         :+:     
#     +:+   +:+    +:+ +:+       +:+        +:+    +:+ +:+    +:+     +:+         +:+     
#    +#+    +#++:++#:  +#++:++#  +#+        +#++:++#:  +#+    +:+     +#+         +#+     
#   +#+     +#+    +#+ +#+       +#+        +#+    +#+ +#+    +#+     +#+         +#+     
#  #+#      #+#    #+# #+#       #+#    #+# #+#    #+# #+#    #+#     #+#         #+#     
# ###       ###    ### ########## ########  ###    ###  ########  ###########     ###     

screen s_recruit(recruitable_pilots):

    layer 'master'
    zorder -1

    add "#e2f9dc"
    text _("RECRUIT")  color g.colors['green'] font 'Lithops-Regular.otf'  xalign 0.5 ypos 70 size 200

    hbox:
        align 0.5,0.5
        if len(recruitable_pilots) <= 2:
            spacing 100
        else:
            spacing 60
        for pilot in recruitable_pilots:
            button at t_interactive:
                action Show('s_recruit_character_info', Dissolve(.2), pilot)
                sensitive g.money >= pilot.price and not pilot in TEAM
                vbox:
                    xsize 300
                    button:
                        ysize 240
                        vbox:
                            text pilot.name.upper() style 'style_big_white_text' color g.colors['green']
                            add pilot.img_side_eyes() xysize(300,100)

                            fixed:
                                xalign 0.5
                                ypos 5
                                xysize(300,140)
                                vbox:
                                    text _("HP: [pilot.health]/[pilot.max_health]") xalign 0.0 style 'style_big_white_text' color g.colors['green']
                                    text _("EXP: [pilot.xp]") xalign 0.0 style 'style_big_white_text' color g.colors['green']
                    button:
                        if show_debug_menu:
                            add "#000"
                        xysize 300,120
                        # action Call('l_recruit',pilot)
                        hbox:
                            vbox:
                                spacing -10
                                text _("RECRUIT") style 'style_3d_big_txt' size 45
                                text _("> cost:") style 'style_3d_big_txt'
                            text _("[pilot.price]") style 'style_3d_big_txt' yalign 0.5 size 120:
                                at transform:
                                    rotate 15 transform_anchor True anchor (0.3,0.65)
    
    button at t_interactive:
        action Call('l_close_recruit')
        align(0.5,0.9)
        text _("> SKIP")  style 'style_3d_big_txt' size 80



#       ::: :::::::::  :::::::::: ::::::::  :::::::::  :::    ::: ::::::::::: ::::::::::: 
#      :+:  :+:    :+: :+:       :+:    :+: :+:    :+: :+:    :+:     :+:         :+:     
#     +:+   +:+    +:+ +:+       +:+        +:+    +:+ +:+    +:+     +:+         +:+     
#    +#+    +#++:++#:  +#++:++#  +#+        +#++:++#:  +#+    +:+     +#+         +#+     
#   +#+     +#+    +#+ +#+       +#+        +#+    +#+ +#+    +#+     +#+         +#+     
#  #+#      #+#    #+# #+#       #+#    #+# #+#    #+# #+#    #+#     #+#         #+#     
# ###       ###    ### ########## ########  ###    ###  ########  ###########     ###     

# inspect pilot before deciding recruit or not
screen s_recruit_character_info(pilot):
    use s_character_info(pilot)
    dismiss:
        action Confirm(_(f"Recruit? Cost {pilot.price}, currently {g.money}"), Call('l_recruit', pilot), [Hide('s_recruit_character_info', Dissolve(.2)),Call('l_close_pop_up')])

label l_recruit(pilot):
    hide screen s_recruit_character_info
    $ remove_blur_master()
    if pilot:
        $ g.money -= pilot.price
        "[pilot.name] joins your team!"
        $ TEAM.append(pilot)
    hide screen s_recruit
    hide screen s_result_screen
    with transition_bars
    return

label l_close_recruit():
    hide screen s_recruit
    return
                            

            

