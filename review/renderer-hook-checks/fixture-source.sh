#!/usr/bin/env bash
set -eu

# Emit the save generator used for the matched captures without copying the game test.
sed '/state->fillOrgStartingProperty();/a\
	if (!state->saveGame(".amp/in/orb-backup/city.save")) return 1;
/Battle::enterBattle(\*state);/q' tests/test_gravlift_ai_battle.cpp
printf '\treturn state->saveGame(".amp/in/orb-backup/battle.save") ? 0 : 1;\n}\n'
