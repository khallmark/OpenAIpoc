# The 3D map renderer, built apart from the game. See README.md.
cmake_minimum_required(VERSION 3.30)
project(Live3D LANGUAGES C CXX)

set(OPENAPOC_SDK "${CMAKE_CURRENT_SOURCE_DIR}/../.." CACHE PATH
	"Checkout of the game, for its C headers and its copies of glm and miniz")
# The models and shaders live on develop. Build from one known state of them.
set(LIVE3D_LIBRARY_REVISION a9a5975c9e7fb02589380d195f954fd9e8b2e218 CACHE STRING
	"Commit of the model library")

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
set(CMAKE_CXX_VISIBILITY_PRESET hidden)
set(CMAKE_VISIBILITY_INLINES_HIDDEN ON)

find_package(Git REQUIRED)
find_package(SDL2 REQUIRED)
find_package(Threads REQUIRED)
find_package(Boost REQUIRED)
find_program(NODE node REQUIRED)
if(APPLE)
	# macOS has neither library. ANGLE provides both over Metal.
	set(ANGLE_DIR "${CMAKE_BINARY_DIR}/angle" CACHE PATH "ANGLE's include and lib folders")
	foreach(name EGL GLESv2)
		find_library(ANGLE_${name} ${name} PATHS "${ANGLE_DIR}/lib" NO_DEFAULT_PATH REQUIRED)
	endforeach()
	add_library(OpenGL::EGL SHARED IMPORTED)
	add_library(OpenGL::GLES3 SHARED IMPORTED)
	set_target_properties(OpenGL::EGL PROPERTIES IMPORTED_LOCATION "${ANGLE_EGL}"
		INTERFACE_INCLUDE_DIRECTORIES "${ANGLE_DIR}/include")
	set_target_properties(OpenGL::GLES3 PROPERTIES IMPORTED_LOCATION "${ANGLE_GLESv2}"
		INTERFACE_INCLUDE_DIRECTORIES "${ANGLE_DIR}/include")
else()
	find_package(OpenGL REQUIRED COMPONENTS EGL GLES3)
endif()

set(library "${CMAKE_BINARY_DIR}/library-${LIVE3D_LIBRARY_REVISION}")
if(NOT EXISTS "${library}/done")
	set(archive "${CMAKE_BINARY_DIR}/library.tar")
	set(git "${GIT_EXECUTABLE}" -C "${CMAKE_CURRENT_SOURCE_DIR}")
	execute_process(COMMAND ${git} cat-file -e "${LIVE3D_LIBRARY_REVISION}^{commit}"
		RESULT_VARIABLE missing ERROR_QUIET)
	if(missing)
		execute_process(COMMAND ${git} fetch --depth 1 origin "${LIVE3D_LIBRARY_REVISION}"
			COMMAND_ERROR_IS_FATAL ANY)
	endif()
	# Paths of a Git archive count from the top of the repository.
	execute_process(COMMAND ${git} rev-parse --show-toplevel OUTPUT_VARIABLE top
		OUTPUT_STRIP_TRAILING_WHITESPACE COMMAND_ERROR_IS_FATAL ANY)
	execute_process(COMMAND "${GIT_EXECUTABLE}" -C "${top}" archive -o "${archive}"
		"${LIVE3D_LIBRARY_REVISION}" cmake/CityModels.cmake tools/bake_viewer_shaders.mjs
		tools/bake_ground_fx.mjs tools/bake_live3d.py tools/city-explorer
		COMMAND_ERROR_IS_FATAL ANY)
	file(ARCHIVE_EXTRACT INPUT "${archive}" DESTINATION "${library}")
	file(REMOVE "${archive}")
	file(TOUCH "${library}/done")
endif()
set(explorer "${library}/tools/city-explorer")

set(baked "${CMAKE_BINARY_DIR}/baked")
file(MAKE_DIRECTORY "${baked}")
set(baker "${library}/tools/bake_viewer_shaders.mjs")
foreach(kind live models)
	set(header_live cityshaders.h)
	set(header_models modelshaders.h)
	add_custom_command(OUTPUT "${baked}/${header_${kind}}"
		COMMAND "${NODE}" "${baker}" "${explorer}/renderer.js" "${baked}/${header_${kind}}" ${kind}
		DEPENDS "${baker}" VERBATIM)
endforeach()
add_custom_command(OUTPUT "${baked}/citymodels.h"
	COMMAND "${CMAKE_COMMAND}" "-DOUTPUT=${baked}/citymodels.h"
		"-DMODELS=${explorer}/models/city-wall.glb,${explorer}/models/city-port.glb"
		-P "${library}/cmake/CityModels.cmake"
	DEPENDS "${library}/cmake/CityModels.cmake" VERBATIM)

file(GLOB sources CONFIGURE_DEPENDS src/*.cpp)
set(miniz "${OPENAPOC_SDK}/dependencies/miniz")
file(GLOB miniz_sources "${miniz}/miniz*.c")
add_library(OpenApoc_Live3d MODULE ${sources} ${miniz_sources}
	"${baked}/cityshaders.h" "${baked}/modelshaders.h" "${baked}/citymodels.h")
target_include_directories(OpenApoc_Live3d PRIVATE src "${baked}" "${OPENAPOC_SDK}"
	"${OPENAPOC_SDK}/dependencies/glm" "${miniz}")
target_compile_definitions(OpenApoc_Live3d PRIVATE _USE_MATH_DEFINES GLM_ENABLE_EXPERIMENTAL)
target_link_libraries(OpenApoc_Live3d PRIVATE OpenGL::GLES3 OpenGL::EGL SDL2::SDL2 Boost::headers
	Threads::Threads)
set(mod "${CMAKE_BINARY_DIR}/live3d")
set_target_properties(OpenApoc_Live3d PROPERTIES OUTPUT_NAME maprenderer PREFIX ""
	LIBRARY_OUTPUT_DIRECTORY "$<1:${mod}>")
configure_file("${explorer}/scenes/city-alien.bin" "${mod}/city-alien.bin" COPYONLY)
configure_file("${explorer}/scenes/toronto.bin" "${mod}/toronto.bin" COPYONLY)

find_program(UV uv)
if(UV)
	add_custom_command(OUTPUT "${mod}/models.dat"
		COMMAND "${UV}" run "${library}/tools/bake_live3d.py" "${mod}/models.dat"
		DEPENDS "${library}/tools/bake_live3d.py" VERBATIM)
	add_custom_target(models ALL DEPENDS "${mod}/models.dat")
endif()
