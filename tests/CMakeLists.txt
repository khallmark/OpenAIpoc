PROJECT (OpenApoc_Tests CXX C)

# Linked into every test: keeps win32 debug-CRT assert/RTC dialogs from blocking headless runs
# An empty file (#ifdef'd out) on non-win32
set(TEST_SUPPORT_SOURCES test_windows_report_mode.cpp)

add_executable(test_framefilter test_framefilter.cpp ${TEST_SUPPORT_SOURCES})
target_link_libraries(test_framefilter OpenApoc_Framework)
add_dependencies(test_framefilter crt)
add_test(NAME test_framefilter COMMAND test_framefilter $<TARGET_FILE:crt>)

add_executable(test_maprenderer test_maprenderer.cpp
		${CMAKE_SOURCE_DIR}/game/ui/tileview/maprenderer.cpp ${TEST_SUPPORT_SOURCES})
target_link_libraries(test_maprenderer OpenApoc_Framework)
add_dependencies(test_maprenderer plan)
add_test(NAME test_maprenderer COMMAND test_maprenderer $<TARGET_FILE:plan>)
set_tests_properties(test_maprenderer PROPERTIES TIMEOUT 30)

add_executable(test_mapscene test_mapscene.cpp
		${CMAKE_SOURCE_DIR}/game/ui/tileview/mapscene.cpp
		${CMAKE_SOURCE_DIR}/game/ui/tileview/mapscene_battle.cpp ${TEST_SUPPORT_SOURCES})
target_link_libraries(test_mapscene OpenApoc_Library OpenApoc_Framework OpenApoc_GameState)
add_test(NAME test_mapscene COMMAND test_mapscene)

set (TEST_LIST test_rect test_voxel test_tilemap test_rng test_images
		test_unicode test_colour test_backtrace test_strings
		test_gravlift_lineoffire test_gravlift_floor_overlap test_zero_cost_map_part
		test_squad_assignment test_starting_base)

foreach(TEST ${TEST_LIST})
		add_executable(${TEST} ${TEST}.cpp ${TEST_SUPPORT_SOURCES})
		# Just add all libs?
		target_link_libraries(${TEST} OpenApoc_Library OpenApoc_Framework
				OpenApoc_GameState)
		target_compile_definitions(${TEST} PRIVATE -DUNIT_TEST)
		set(test_args)
		if("${TEST}" STREQUAL "test_starting_base")
				list(APPEND test_args --Game.ModPath=${CMAKE_SOURCE_DIR}/data/mods --Game.Mods=base
						--Game.Save.Directory=${CMAKE_CURRENT_BINARY_DIR}/starting-base-saves
						--OpenApoc.NewFeature.SeedRng=false --Config.Read=false --Config.Save=false)
		endif()
		add_test(NAME ${TEST} COMMAND ${TEST}
				--Framework.CD=${CD_PATH} --Framework.Data=${CMAKE_SOURCE_DIR}/data ${test_args})
endforeach()

# test_serialize requires args so needs to be slightly separate
set(TEST test_serialize)
add_executable(${TEST} ${TEST}.cpp ${TEST_SUPPORT_SOURCES})
# Just add all libs?
target_link_libraries(${TEST} OpenApoc_Library OpenApoc_Framework
		OpenApoc_GameState)
target_compile_definitions(${TEST} PRIVATE -DUNIT_TEST)
add_test(NAME ${TEST}_difficulty0 COMMAND ${TEST}
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate
		--Framework.CD=${CD_PATH} --Framework.Data=${CMAKE_SOURCE_DIR}/data)

# test_lab_assignment requires args (same as test_serialize)
set(TEST test_lab_assignment)
add_executable(${TEST} ${TEST}.cpp ${TEST_SUPPORT_SOURCES})
target_link_libraries(${TEST} OpenApoc_Library OpenApoc_Framework
		OpenApoc_GameState)
target_compile_definitions(${TEST} PRIVATE -DUNIT_TEST)
add_test(NAME ${TEST} COMMAND ${TEST}
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate
		--Framework.CD=${CD_PATH} --Framework.Data=${CMAKE_SOURCE_DIR}/data)

function(add_openapoc_test NAME)
	cmake_parse_arguments(AOT "" "" "ARGS" ${ARGN})
	add_executable(${NAME} ${NAME}.cpp ${TEST_SUPPORT_SOURCES})
	target_link_libraries(${NAME} OpenApoc_Library OpenApoc_Framework
			OpenApoc_GameState)
	target_compile_definitions(${NAME} PRIVATE -DUNIT_TEST)
	add_test(NAME ${NAME} COMMAND ${NAME} ${AOT_ARGS}
			--Framework.CD=${CD_PATH} --Framework.Data=${CMAKE_SOURCE_DIR}/data)
endfunction()

# The crash necessarily aborts, and ctest counts an aborted subprocess as failed whatever its
# output says -- so this test crashes a CHILD and asserts on what the child printed.
add_openapoc_test(test_crash_handler)

add_openapoc_test(test_alien_behaviour_option)
add_openapoc_test(test_game_event_pause)
add_openapoc_test(test_city_damage_score)
add_openapoc_test(test_city_explorer)
target_sources(test_city_explorer PRIVATE city_explorer_compare.cpp
	"${CMAKE_SOURCE_DIR}/game/ui/tileview/live3d/toronto.cpp")
target_link_libraries(test_city_explorer OpenApoc_GameUI OpenApoc_Miniz)
if(CITY_NODE)
	add_test(NAME test_city_parts COMMAND "${CMAKE_COMMAND}" -E env
		"CITY_PARTS_TEST=$<TARGET_FILE:test_city_explorer>" "${CITY_NODE}" --test
		"${CMAKE_SOURCE_DIR}/tools/city-explorer/cityparts.test.mjs")
endif()
add_openapoc_test(test_battle_effects)
# The effects of the live 3D battle's module need no graphics, so they are tested as they are.
target_sources(test_battle_effects PRIVATE
	"${CMAKE_SOURCE_DIR}/game/ui/tileview/live3d/effects.cpp")
target_link_libraries(test_battle_effects OpenApoc_GameUI)
if(TARGET OpenApoc_Voxel)
	file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/tile-fixture/models.dat"
		"OAM1\nTEST:3:Idle 4 2 1 -9 7\n\nskipabcdefgh")
	set(scene_module)
	if(TARGET OpenApoc_Live3d)
		set(scene_module "$<TARGET_FILE:OpenApoc_Live3d>")
	endif()
	add_openapoc_test(test_tile_renderer ARGS "$<TARGET_FILE:OpenApoc_Voxel>"
		"${CMAKE_CURRENT_BINARY_DIR}/tile-fixture" ${scene_module})
	add_dependencies(test_tile_renderer OpenApoc_Voxel)
	if(scene_module)
		set(hits "${CMAKE_CURRENT_BINARY_DIR}/tile-fixture/battle-hits.dat")
		set(models "${CMAKE_SOURCE_DIR}/tools/city-explorer/models")
		add_custom_command(OUTPUT "${hits}"
			COMMAND "${CITY_NODE}" "${CMAKE_CURRENT_SOURCE_DIR}/battle_hits.mjs"
				"${models}/glb/battle-hits.glb" "${hits}"
			DEPENDS battle_hits.mjs "${models}/validate.mjs" "${models}/glb/battle-hits.glb" VERBATIM)
		target_sources(test_tile_renderer PRIVATE "${hits}")
		add_dependencies(test_tile_renderer OpenApoc_Live3d)
		add_dependencies(test_city_explorer OpenApoc_Live3d)
		target_sources(test_city_explorer PRIVATE
			"${CMAKE_SOURCE_DIR}/game/ui/tileview/groundlighting.cpp")
		target_include_directories(test_city_explorer PRIVATE "${CMAKE_BINARY_DIR}/game/ui/live3d")
		target_compile_definitions(test_city_explorer PRIVATE TEST_GROUND_LIGHTING)
		# Mesa then needs no display.
		set_tests_properties(test_tile_renderer PROPERTIES ENVIRONMENT "EGL_PLATFORM=surfaceless")
	endif()
endif()
get_filename_component(city_viewer "${CITY_RENDERER_JS}" DIRECTORY)
get_target_property(ui_definitions OpenApoc_GameUI COMPILE_DEFINITIONS)
if("GROUND_GLES" IN_LIST ui_definitions AND EXISTS "${city_viewer}/pages.mjs")
	add_custom_target(check_city_pixels
		COMMAND node "${CMAKE_SOURCE_DIR}/tools/check_city_release.mjs"
			"${city_viewer}" "$<TARGET_FILE:test_city_explorer>"
		DEPENDS test_city_explorer USES_TERMINAL VERBATIM)
endif()
add_openapoc_test(test_weekly_funding)
add_openapoc_test(test_gametime)
add_openapoc_test(test_vec)
add_openapoc_test(test_line)
add_openapoc_test(test_enum_traits)
add_openapoc_test(test_damage_predicates)
add_openapoc_test(test_tactical_ai_retreat)
add_openapoc_test(test_battle_ai_model)
add_openapoc_test(test_economy)
add_openapoc_test(test_organisation)
add_openapoc_test(test_equipment_catalog)
add_openapoc_test(test_diplomacy)
add_openapoc_test(test_research)
add_openapoc_test(test_agent_mission)
add_openapoc_test(test_vehicle_mission)
add_openapoc_test(test_battle_hazard ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_battle_use_item)
add_openapoc_test(test_game_end)
add_openapoc_test(test_harness)
add_openapoc_test(test_harness_control_click)
target_link_libraries(test_harness_control_click OpenApoc_Forms)
add_openapoc_test(test_aequip_harness ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
target_link_libraries(test_aequip_harness OpenApoc_GameUI OpenApoc_Forms)
add_openapoc_test(test_stage_commands)

# A constructor-level SDL failure must return a normal non-zero status rather than being mistaken
# for a successful user-requested quit. WILL_FAIL inverts ordinary exit status but still rejects
# process crashes, so this also locks the clean-failure contract.
add_test(NAME test_framework_initialization_failure
		COMMAND ${CMAKE_COMMAND} -E env SDL_VIDEODRIVER=openapoc-invalid-driver
		$<TARGET_FILE:OpenApoc> --Framework.CD=${CD_PATH}
		--Framework.Data=${CMAKE_SOURCE_DIR}/data)
set_tests_properties(test_framework_initialization_failure PROPERTIES WILL_FAIL TRUE)

add_openapoc_test(test_app_paths)
add_openapoc_test(test_mods)
add_openapoc_test(test_scripts ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_base_die ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_city_rules ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_alien_campaign ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_battle_reinforcements ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_battle_large_unit ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_display_size)
add_openapoc_test(test_ui_animation)
add_openapoc_test(test_ground_vehicle_path ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_ground_vehicle_traffic ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_ambient_traffic_lifecycle ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_landing_pad_selection ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty1
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_ambient_traffic_migration ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_road_uturn_cache ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_road_uturn_recovery ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_road_junction_deadlock ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_psionics ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_tu_reservation ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_unit_ai_priority ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_battle_disruptor_shield ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_city_turbo ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_city_gunnery ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_city_timing ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_battle_original_rules ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_battle_score ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_structural_collapse ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_city_ruins ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
# test_gravlift_lof and test_gravlift_ai_battle are manual investigation
# harnesses that boot a real battle in one of the base game's grav-lift tilesets
# to exercise the real voxel/AI code paths, which needs the fully extracted
# tileset/map/gamestate data CI's minimal cd.iso does not provide. They are
# deliberately not add_test()-ed; build and run them by hand (see the header
# comment in each .cpp for arguments).
set(TEST test_gravlift_lof)
add_executable(${TEST} ${TEST}.cpp ${TEST_SUPPORT_SOURCES})
target_link_libraries(${TEST} OpenApoc_Library OpenApoc_Framework OpenApoc_GameState)
target_compile_definitions(${TEST} PRIVATE -DUNIT_TEST)

set(TEST test_gravlift_ai_battle)
add_executable(${TEST} ${TEST}.cpp ${TEST_SUPPORT_SOURCES})
target_link_libraries(${TEST} OpenApoc_Library OpenApoc_Framework OpenApoc_GameState)

# Manual diagnostic harness for issue #647, run by hand against its
# attached savegame; deliberately not add_test'd.

# Standalone harness, run by hand against a savegame; deliberately not add_test'd.
set(TEST test_mission_end_recheck)
add_executable(${TEST} ${TEST}.cpp ${TEST_SUPPORT_SOURCES})
target_link_libraries(${TEST} OpenApoc_Library OpenApoc_Framework
		OpenApoc_GameState)
target_compile_definitions(${TEST} PRIVATE -DUNIT_TEST)

# Standalone harness for crashed vehicle recovery throughput. Not wired to
# add_test: it is a manually-run before/after comparison, not a regression gate.
set(TEST test_crashed_vehicle_recovery)
add_executable(${TEST} ${TEST}.cpp ${TEST_SUPPORT_SOURCES})
target_link_libraries(${TEST} OpenApoc_Library OpenApoc_Framework
		OpenApoc_GameState)
target_compile_definitions(${TEST} PRIVATE -DUNIT_TEST)

# Manual population/traffic census needs a user-supplied city save, so is not a ctest.
add_executable(traffic_census traffic_census.cpp)
target_link_libraries(traffic_census OpenApoc_Library OpenApoc_Framework OpenApoc_GameState)
target_compile_definitions(traffic_census PRIVATE -DUNIT_TEST)

# test_city_dimension_gate requires args (same as test_serialize)
set(TEST test_city_dimension_gate)
add_executable(${TEST} ${TEST}.cpp ${TEST_SUPPORT_SOURCES})
target_link_libraries(${TEST} OpenApoc_Library OpenApoc_Framework
		OpenApoc_GameState)
target_compile_definitions(${TEST} PRIVATE -DUNIT_TEST)
add_test(NAME ${TEST} COMMAND ${TEST}
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate
		--Framework.CD=${CD_PATH} --Framework.Data=${CMAKE_SOURCE_DIR}/data)

# test_org_relations requires args (same as test_serialize)
set(TEST test_org_relations)
add_executable(${TEST} ${TEST}.cpp ${TEST_SUPPORT_SOURCES})
target_link_libraries(${TEST} OpenApoc_Library OpenApoc_Framework
		OpenApoc_GameState)
target_compile_definitions(${TEST} PRIVATE -DUNIT_TEST)
add_test(NAME ${TEST} COMMAND ${TEST}
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate
		--Framework.CD=${CD_PATH} --Framework.Data=${CMAKE_SOURCE_DIR}/data)

# Regression tests recovered from abandoned implementation branches.
add_openapoc_test(test_aequipment_fire_hazard)
add_openapoc_test(test_alien_building)
add_openapoc_test(test_alien_raid_queries)
add_openapoc_test(test_base_exposure)
add_openapoc_test(test_battle_item_fire)
add_openapoc_test(test_battle_mappart_fire)
add_openapoc_test(test_city_portals ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_organisation_finance ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_pathfinding ARGS
		${CMAKE_SOURCE_DIR}/data/mods/base/data/submods/org.openapoc.base/difficulty0
		${CMAKE_SOURCE_DIR}/data/mods/base/base_gamestate)
add_openapoc_test(test_ufo_withdrawal)
add_openapoc_test(test_ufoincursion)
add_openapoc_test(test_unit_ai_behavior)
add_openapoc_test(test_unit_ai_helper)
add_openapoc_test(test_vequipmenttype)
