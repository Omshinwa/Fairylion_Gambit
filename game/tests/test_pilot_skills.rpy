# Tests for the skills data (src/PILOT_SKILLS.rpy)

testsuite pilot_skills:
    testcase driving_related_skills_exist:
        $ unknown = [skill for skill in DRIVING_RELATED_SKILLS if skill not in SKILLLIST]
        $ assert not unknown, f"DRIVING_RELATED_SKILLS: not in SKILLLIST: {unknown}"
