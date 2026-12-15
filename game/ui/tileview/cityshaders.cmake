# Compile the same GLSL ES strings as WebGL2. No JS runtime or game data is
# needed to build the native renderer.
file(READ "${RENDERER}" source)
foreach(part sunlight projection vs fs)
    string(REGEX MATCH "const ${part} *= *`([^`]*)`" block "${source}")
    if(NOT block)
        message(FATAL_ERROR "Missing ${part} shader in ${RENDERER}")
    endif()
    string(REPLACE "\${sunlight}" "${sunlight}" ${part} "${CMAKE_MATCH_1}")
    string(REPLACE "\${projection}" "${projection}" ${part} "${${part}}")
endforeach()
file(WRITE "${OUTPUT}" "constexpr char cityVertex[] = R\"GLSL(${vs})GLSL\";\nconstexpr char cityFragment[] = R\"GLSL(${fs})GLSL\";\n")
