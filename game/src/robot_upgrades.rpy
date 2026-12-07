# ROBOT UPGRADES (story mode). See Robots in ai_prompt/SPECS.md.
#   - An upgrade belongs to a robot class, not to one robot: robot_class_upgrades[robot.type] is a set of ids of ROBOT_UPGRADES.
#     An upgrade bought for the PAWNS upgrades every PAWN, the ones bought later too.
#   - They're bought from the United Nations (src/un_shop.rpy). The test labels give them too.
#   - 'tech', the RESEARCH LAB: when a robot of the class doesn't fight, +2 TECH at the new day (ship_new_day in src/ship.rpy).
#   - robot_classes: the player's robots by class, with how many of each (the CHESSMEN tab of the RESERVE, src/reserve.rpy, the shop).

define ROBOT_UPGRADES = { # id: (name, what it does)
    'tech': (_("RESEARCH LAB"), _("When this robot doesn't fight: +2 TECH.")),
}
define ROBOT_UPGRADE_TECH = 2 # TECH a day from a resting robot with a RESEARCH LAB
default robot_class_upgrades = {} # robot type ('^', '+'...): set of upgrade ids

init python:
    def robot_upgrades(robot):
        """The ids of the upgrades of the robot's class. Takes a robot or a robot type."""
        robot_type = getattr(robot, 'type', robot)
        return robot_class_upgrades.get(robot_type, set())

    def robot_has_upgrade(robot, upgrade):
        return upgrade in robot_upgrades(robot)

    def robot_add_upgrade(robot, upgrade):
        """Every robot of the class gets it. Takes a robot or a robot type."""
        robot_type = getattr(robot, 'type', robot)
        robot_class_upgrades[robot_type] = set(robot_upgrades(robot_type)) | {upgrade}

    def robot_classes():
        """The player's robots by class: [(type, how many)], strongest first (DEFAULT_ROBOT's order)."""
        counts = {}
        for robot in ROBOTS:
            counts[robot.type] = counts.get(robot.type, 0) + 1
        return [(robot_type, counts[robot_type]) for robot_type in DEFAULT_ROBOT if robot_type in counts]

    def robot_upgrades_after_load():
        """A save from when each robot had its own upgrades (robot.upgrades): its class gets them."""
        for robot in getattr(store, 'ROBOTS', None) or []:
            upgrades = robot.__dict__.pop('upgrades', None)
            for upgrade in upgrades or ():
                robot_add_upgrade(robot, upgrade)

init 1 python: # after the define of config.after_load_callbacks (src/debug.rpy)
    config.after_load_callbacks.append(robot_upgrades_after_load)
