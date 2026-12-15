option(BUILD_EXTRACTOR "Build the initial gamestate extractor tool" ON)
option(BUILD_IMAGEDUMP "Build a tool that dumps apoc images as png files" ON)
option(BUILD_GAMESTATESERIALIZEGEN "Build a that regenerates the gamestate
serialization code" ON)
option(BUILD_EDITOR "Build the gamestate editor tool" OFF)
option(BUILD_DUMPEVERYTHING "Tool that dumps all known images" OFF)
option(BUILD_SERIALIZATIONTOOL "Tool to work with serialized gamestate
archives" ON)


if(BUILD_EXTRACTOR)
		add_subdirectory(extractors)

		# Opt-in only: the offline page embeds the player's CD data.
		set(CITY_EXPLORER_HTML "${CMAKE_BINARY_DIR}/city-explorer/index.html")
		add_custom_target(city-prototype
			COMMAND uv run "${CMAKE_CURRENT_SOURCE_DIR}/city-explorer/assemble.py"
				"${CD_PATH}" --output "${CITY_EXPLORER_HTML}"
			COMMAND node "${CMAKE_CURRENT_SOURCE_DIR}/city-explorer/validate.mjs" "${CITY_EXPLORER_HTML}"
			BYPRODUCTS "${CITY_EXPLORER_HTML}"
			WORKING_DIRECTORY "${CMAKE_SOURCE_DIR}"
			VERBATIM)
		add_dependencies(city-prototype OpenApoc extract-data)
		if(ENABLE_TESTS)
			add_custom_command(TARGET city-prototype POST_BUILD
				COMMAND node "${CMAKE_CURRENT_SOURCE_DIR}/check_city_explorer.mjs"
					"${CITY_EXPLORER_HTML}" "$<TARGET_FILE:test_city_explorer>"
				VERBATIM)
		endif()
endif()

if(BUILD_EDITOR)
		add_subdirectory(editor)
endif()

if (BUILD_IMAGEDUMP)
		add_subdirectory(imagedump)
endif()

if (BUILD_DUMPEVERYTHING)
		add_subdirectory(dump_everything)
endif()

if (BUILD_SERIALIZATIONTOOL)
		add_subdirectory(serialization_tool)
endif()

if (BUILD_LAUNCHER)
		add_subdirectory(launcher)
endif()

# GameState serialization code generator isn't optional
add_subdirectory(code_generators)
