# Writes the City's GLB models as a C++ header at build time, for authored() in
# citymodel.cpp. The build needs no other tool for it, and stops at a file that is
# missing or that the reader cannot draw.
#
#   cmake -DOUTPUT=citymodels.h -DMODELS=a.glb,b.glb -P CityModels.cmake
#
# See "City parts" in tools/city-explorer/models/README.md for the format.
cmake_minimum_required(VERSION 3.30)
string(REPLACE "," ";" models "${MODELS}")
set(arrays "")
set(parts "")
set(names "")

function(get out)
	string(JSON value ERROR_VARIABLE error GET "${json}" ${ARGN})
	if(error)
		string(JOIN "." path ${ARGN})
		message(FATAL_ERROR "City model ${file} has no ${path}")
	endif()
	set(${out} "${value}" PARENT_SCOPE)
endfunction()

# The place of an accessor's first byte in the file.
function(locate out count index type width)
	get(kind accessors ${index} type)
	get(number accessors ${index} componentType)
	if(NOT kind STREQUAL type OR NOT number EQUAL width)
		message(FATAL_ERROR "City model ${file}: ${name} has ${kind} data of type ${number}, not ${type} of type ${width}")
	endif()
	get(view accessors ${index} bufferView)
	string(JSON stride ERROR_VARIABLE none GET "${json}" bufferViews ${view} byteStride)
	if(none STREQUAL "NOTFOUND")
		message(FATAL_ERROR "City model ${file}: ${name} has interleaved data")
	endif()
	set(place ${start})
	foreach(offset IN ITEMS "accessors;${index}" "bufferViews;${view}")
		string(JSON bytes ERROR_VARIABLE none GET "${json}" ${offset} byteOffset)
		if(none STREQUAL "NOTFOUND")
			math(EXPR place "${place}+${bytes}")
		endif()
	endforeach()
	get(length accessors ${index} count)
	set(${out} ${place} PARENT_SCOPE)
	set(${count} ${length} PARENT_SCOPE)
endfunction()

set(number 0)
foreach(file IN LISTS models)
	if(NOT EXISTS "${file}")
		message(FATAL_ERROR "City model ${file} is missing. The game cannot draw its city without it.")
	endif()
	file(READ "${file}" bytes HEX)
	# "glTF", version 2, then the length of the JSON chunk in little endian.
	if(NOT bytes MATCHES "^676c544602000000........(..)(..)(..)(..)4a534f4e")
		message(FATAL_ERROR "City model ${file} is not a GLB file")
	endif()
	math(EXPR size "0x${CMAKE_MATCH_4}${CMAKE_MATCH_3}${CMAKE_MATCH_2}${CMAKE_MATCH_1}")
	math(EXPR start "28+${size}")
	file(READ "${file}" json OFFSET 20 LIMIT ${size})
	string(REGEX REPLACE "(..)" "0x\\1," bytes "${bytes}")
	string(APPEND arrays "constexpr unsigned char cityModel${number}[] = {${bytes}};\n")
	string(JSON count LENGTH "${json}" nodes)
	math(EXPR last "${count}-1")
	foreach(i RANGE ${last})
		get(name nodes ${i} name)
		if(name IN_LIST names)
			message(FATAL_ERROR "City model ${file}: ${name} exists twice")
		endif()
		list(APPEND names "${name}")
		foreach(turn IN ITEMS rotation scale matrix)
			string(JSON value ERROR_VARIABLE none GET "${json}" nodes ${i} ${turn})
			if(none STREQUAL "NOTFOUND")
				message(FATAL_ERROR "City model ${file}: apply the ${turn} of ${name}")
			endif()
		endforeach()
		get(mesh nodes ${i} mesh)
		string(JSON count LENGTH "${json}" meshes ${mesh} primitives)
		math(EXPR final "${count}-1")
		foreach(j RANGE ${final})
			get(slot meshes ${mesh} primitives ${j} material)
			get(material materials ${slot} name)
			# Either one colour of the palette, or a picture that the caller of authored() lays on.
			set(ink -1)
			set(picture "")
			set(places 0)
			if(material MATCHES "^ink-([0-9]+)$" AND CMAKE_MATCH_1 LESS 256)
				set(ink ${CMAKE_MATCH_1})
			elseif(material MATCHES "^[a-z]+$")
				set(picture ${material})
				get(places meshes ${mesh} primitives ${j} attributes TEXCOORD_0)
				locate(places count ${places} VEC2 5126)
			else()
				message(FATAL_ERROR "City model ${file}: ${name} has the material ${material}, not ink-0 to ink-255 or a picture")
			endif()
			get(points meshes ${mesh} primitives ${j} attributes POSITION)
			get(light meshes ${mesh} primitives ${j} attributes COLOR_0)
			get(indices meshes ${mesh} primitives ${j} indices)
			locate(points count ${points} VEC3 5126)
			locate(light count ${light} VEC4 5123)
			locate(indices count ${indices} SCALAR 5123)
			string(APPEND parts
				"\t{\"${name}\", \"${picture}\", cityModel${number}, ${ink}, ${points}, ${places}, ${light}, ${indices}, ${count}},\n")
		endforeach()
	endforeach()
	math(EXPR number "${number}+1")
endforeach()

file(WRITE "${OUTPUT}" "// Written by cmake/CityModels.cmake. Offsets are in bytes from the start of the file.
${arrays}constexpr struct
{
	const char *name, *picture;
	const unsigned char *file;
	int ink, points, places, light, indices, count;
} cityParts[] = {
${parts}};
")
