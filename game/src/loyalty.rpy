# LOYALTY
# Trust is a pilot's affinity with lelouch. It sets their loyalty level:
# lelouch has his own Trust (lelouch.trust) too, and follows the same rules. If he leaves, it's a game over (l_lelouch_desert).
#
# starts at 1 point (AFFINITY_DEFAULT in src/affinity.rpy)
#
#   Trust        Level   Effect
#   20+          A     +2 HP per rest.
#   10 to 19     B     Normal.
#   0 to 9       C     Default. Won't fight if they could die: 1 small heart.
#   -1 to -10    D     Only fights with full HEALTH.
#   below -10    E     Same as D. May leave the group each new day (l_new_day in src/day.rpy):
#                       9% per point of Trust below -10 (-11: 9%, -15: 45%, -21: 99%, -22 or less: 100%).
#
# Small hearts are HP the pilot won't risk: they can only be deployed with more HP than that.
# A 1-HP pilot at C has no big heart, so they can't be deployed.
# Roguelite: every pilot is locked at B.

define LOYALTY_E = 0
define LOYALTY_D = 1
define LOYALTY_C = 2
define LOYALTY_B = 3
define LOYALTY_A = 4

# (light, dark) per level, indexed by loyalty_of() / TRUST_TO_LOYALTY()
# old version
# define LOYALTY_COLORS = [("#9fb39c","#789070"), ("#e2da89","#e5b24a"), ("#a0e79e","#47a878"),  ("#9ee0e7","#7584c2"), ("#ff93c5","#d55170")]

define LOYALTY_COLORS = [("#374233", "#838e82"), ("#a2c5c6","#637b86"), ("#95b949","#188486"), ("#f2e35e","#986824"), ("#ff4fa1","#870020")]
define LOYALTY_TO_NAME = [_('Worst'),_('Bad'),_('Average'),_('Good'),_('Best')]
define LOYALTY_LETTERS = ['E', 'D', 'C', 'B', 'A'] # the Relationships table's grades (s_affinity_value in src/affinity.rpy)
define LOYALTY_EMOJI = ["💀", "🤢", "😐", "🙂", "😄"] # skull, sick, neutral, smile, big smile
define LOYALTY_THRESHOLD = [float('-inf'), -10, 0, 10, 20] # lowest Trust of each level, E D C B A

init python:
    def TRUST_TO_LOYALTY(trust):
        """The highest level whose LOYALTY_THRESHOLD the trust reaches."""
        return max(level for level, lowest in enumerate(LOYALTY_THRESHOLD) if trust >= lowest)

    def loyalty_of(pilot):
        """A pilot's loyalty level. Use this rather than TRUST_TO_LOYALTY(pilot.trust)."""
        if rogue: # roguelite: everyone is locked at B
            return LOYALTY_B
        return TRUST_TO_LOYALTY(pilot.trust)

    def loyalty_color(pilot):
        return LOYALTY_COLORS[loyalty_of(pilot)]

    def loyalty_reserved_health(pilot):
        """How many hearts are small: HP the pilot won't risk in a battle."""
        level = loyalty_of(pilot)
        if level <= LOYALTY_D:
            reserved = max(1, pilot.max_health - 1)
        elif level == LOYALTY_C:
            reserved = 1
        else:
            reserved = 0
        # pilot.max_health - 1, guarantees that 1 HP pilots can still pilot
        return reserved

    def loyalty_rest_bonus(pilot):
        """Extra HP a pilot gets each time they rest (A: +2 instead of +1)."""
        if loyalty_of(pilot) == LOYALTY_A:
            return 1
        return 0

    def loyalty_can_deploy(pilot):
        """A pilot can be deployed only with more HP than they keep in reserve.
        Not in the PREPARATION menu, which only makes a formation (src/formations.rpy): the quick-load checks it."""
        if formation_editing:
            return True
        return pilot.health > loyalty_reserved_health(pilot)

    def loyalty_passive_desc(pilot):
        """Text for the loyalty passive in the pilot stats screen. None if there is none (C with no small heart)."""
        level = loyalty_of(pilot)
        if level == LOYALTY_A:
            return _("+2 HP when resting.")
        if level == LOYALTY_B:
            return _("Will fight to the death.")
        if level == LOYALTY_C and loyalty_reserved_health(pilot):
            return _("Won't fight if they could die.")
        if level == LOYALTY_D:
            return _("Only fights with full HEALTH.")
        if level == LOYALTY_E:
            return _("Only fights with full HEALTH. May leave the group.")
        return None

    def loyalty_refuse_notify(pilot):
        """Tell the player why a pilot can't be deployed."""
        renpy.play("sound/board/cancel.wav", channel='audio')
        if loyalty_of(pilot) <= LOYALTY_D:
            message = __("{name} only fights with full HEALTH: LOYALTY too low.").format(name=pilot.name)
        else:
            message = __("{name} won't fight while they could die.").format(name=pilot.name)
        renpy.show_screen('s_loyalty_refuse', message=message, color=loyalty_color(pilot))
        renpy.restart_interaction() # called from click callbacks: make sure it gets drawn

    def loyalty_leave_chance(pilot):
        """Chance that a pilot leaves the group on a new day. 0 above E rank."""
        if loyalty_of(pilot) != LOYALTY_E:
            return 0.0
        return min(1.0, (LOYALTY_THRESHOLD[LOYALTY_D] - pilot.trust) * 0.09)

    def loyalty_deserters():
        """E pilots who leave the group today (l_new_day). Never generic pilots.
        lelouch comes first: his leaving is a game over (l_lelouch_desert), so the others don't get their talk."""
        deserters = [pilot for pilot in TEAM
            if affinity_counts(pilot)
            and renpy.random.random() < loyalty_leave_chance(pilot)]
        deserters.sort(key=lambda pilot: pilot is not lelouch) # stable: lelouch first, then TEAM order
        return deserters

    def gain_trust(pilot, amount):
        """Change a pilot's Trust (their affinity with lelouch). Returns the change applied."""
        pilot.trust += amount
        return amount

# Short message shown over the board when a pilot refuses to be deployed
screen s_loyalty_refuse(message, color):
    zorder 100
    frame at notify_appear:
        style 'empty'
        xalign 0.5
        ypos 20
        padding (30, 12)
        background Solid("#000c")
        hbox:
            spacing 15
            add "heart big" matrixcolor ColorizeMatrix(color[1], color[0]) xysize (50,50) fit "contain" yalign 0.5
            text message font "FONT_bold" size 38 color "#fff" yalign 0.5
    timer 3.25 action Hide('s_loyalty_refuse')
