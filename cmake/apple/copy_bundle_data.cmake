# Copy OpenApoc data/ into an .app, excluding original-game images and symlinks.
#   cmake -D SRC=... -D DST=... -D LOCK=... -P cmake/apple/copy_bundle_data.cmake
# Only listed public files are copied. -D EXTRACTED=ON adds the base game that this
# machine extracted, for local and iOS builds. Never distribute such an app.

if(NOT DEFINED SRC OR NOT DEFINED DST OR NOT DEFINED LOCK)
	message(FATAL_ERROR "copy_bundle_data.cmake requires SRC, DST and LOCK")
endif()

if(NOT EXISTS "${SRC}")
	message(FATAL_ERROR "data source does not exist: ${SRC}")
endif()

function(copy_extracted)
	file(GLOB_RECURSE entries RELATIVE "${SRC}" "${SRC}/*")
	foreach(name IN LISTS entries)
		if(name MATCHES "\\.(iso|cue|bin)$" OR IS_SYMLINK "${SRC}/${name}")
			continue()
		endif()
		get_filename_component(dir "${DST}/${name}" DIRECTORY)
		file(MAKE_DIRECTORY "${dir}")
		file(COPY_FILE "${SRC}/${name}" "${DST}/${name}" ONLY_IF_DIFFERENT)
	endforeach()
endfunction()

# extract-data calls this too, before or after the app is assembled. It must not
# take the module away, and it adds nothing to a public app.
if(NOT DEFINED MODULE AND EXISTS "${LOCK}.app-managed")
	if(EXTRACTED)
		file(LOCK "${LOCK}")
		copy_extracted()
	endif()
	return()
endif()

file(LOCK "${LOCK}")

if(EXISTS "${DST}")
	file(REMOVE_RECURSE "${DST}")
endif()
file(MAKE_DIRECTORY "${DST}")

include("${CMAKE_CURRENT_LIST_DIR}/../public_data.cmake")
file(REAL_PATH "${SRC}" src)
public_data("${src}")
if(EXTRACTED)
	copy_extracted()
endif()

if(MODULE)
	get_filename_component(root "${src}" DIRECTORY)
	live3d_data("${root}")
	get_filename_component(name "${MODULE}" NAME)
	public_file("${MODULE}" "mods/live3d/${name}")
endif()
