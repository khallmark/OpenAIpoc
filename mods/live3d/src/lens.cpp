#include "lens.h"
#include <algorithm>
#include <stdexcept>

namespace OpenApoc
{
namespace
{
// Lengths are pixels at zoom 1: a texel of the map times the square root of 2. "Near" grows
// toward the viewer. `lens` holds the eye from the middle of the map and one over its distance
// to the target, where the scale is that of the parallel view. The near plane is 4 from the eye.
constexpr char helpers[] = R"(
uniform vec4 lens;
vec3 lensAhead() { return vec3(angle.xy*angle.w,angle.z); }
float lensWidth(float near) { return lens.w>0. ? (dot(lens.xyz,lensAhead())-near)*lens.w : 1.; }
vec4 lensClip(vec2 at, float near) {
    if (lens.w==0.) return vec4(at,-near/6000.,1.);
    float w=lensWidth(near);
    return vec4(at,w-8.*lens.w,w);
}
float lensNear(float d) {
    if (lens.w==0.) return -6000.*(2.*d-1.);
    return dot(lens.xyz,lensAhead())-4./max(1e-7,1.-d);
}
// Bring a position nearer to the viewer without moving it on the screen.
vec4 lensPull(vec4 p, float by) {
    if (lens.w==0.) p.z-=by/6000.;
    else p.z=p.w*(1.-8.*lens.w/max(p.w-by*lens.w,4.*lens.w));
    return p;
}
vec3 lensEye(vec3 at) {
    if (lens.w==0.) return lensAhead();
    return normalize(lens.xyz-(at-center)*vec3(1.41421356,1.41421356,2.30940108));
}
)";

int replace(std::string &text, const std::string &from, const std::string &to)
{
	int count = 0;
	for (size_t at = 0; (at = text.find(from, at)) != std::string::npos; at += to.size(), count++)
		text.replace(at, from.size(), to);
	return count;
}

bool has(const std::string &text, const char *part) { return text.find(part) != std::string::npos; }

size_t lineEnd(const std::string &text, size_t at) { return text.find('\n', at) + 1; }

// The city's shaders come with a perspective, which was meant for flying a craft.
void fly(std::string &s)
{
	replace(s, "const bool flight=false;", "uniform bool flight;");
	// The bare land lies under everything up to the horizon.
	replace(s, "gl_Position=vec4(corner,.99999,1.);",
	        "gl_Position=vec4(corner,.99999,1.);\n   if(flight){world=vec3(center.xy+corner*40000.,"
	        "level);gl_Position=project(world);gl_Position.z=.99999*gl_Position.w;}");
	replace(s, "if(z>.9)gl_Position.z=", "if(!flight&&z>.9)gl_Position.z=");
	// The fog of a low flight would hide a city that is seen from a hill.
	replace(s, "(flight?.00166:.00021)", "(flight?.00035:.00021)");
	// Each pixel is seen from its own side.
	if (replace(
	        s, "vec3 back=world-.5*toward,front=world+.5*toward;",
	        "vec3 way=flight?normalize(center-world):toward,back=world-.5*way,front=world+.5*way;"))
	{
		const std::string at = "uniform vec3 toward;";
		std::string more = at;
		if (!has(s, "uniform bool flight;"))
			more += "uniform bool flight;";
		if (!has(s, "uniform vec3 center;"))
			more += "uniform vec3 center;";
		replace(s, at, more);
	}
	// A picture stands as far before the ground as in the parallel view.
	replace(s, "gl_Position=project(place[3].xyz)+vec4(quad.xy+q*quad.zw,-.004,0.);",
	        "gl_Position=project(place[3].xyz)+vec4(quad.xy+q*quad.zw,-.004,0.);\n  "
	        "if(flight){float f=gl_Position.w;gl_Position.z=f*(1.-1./max(f-20.,.6));}");
	replace(s,
	        "if(base.a==0. && flight && waterTime>=0.)return "
	        "vec4(stormSky(normalize(world-camera)),1.);",
	        "if(base.a==0. && flight){\n  vec3 ray=normalize(world-camera);\n  "
	        "if(waterTime>=0.)return vec4(stormSky(ray),1.);\n  "
	        "vec3 low=mix(vec3(.67,.78,.86),vec3(.105,.17,.29),night),"
	        "high=mix(vec3(.24,.42,.70),vec3(.012,.018,.05),night);\n  "
	        "return vec4(mix(low,high,pow(clamp(ray.z,0.,1.),.5)),1.);\n }");
}
} // namespace

std::string withLens(std::string s)
{
	fly(s);
	// The scenery's own fragment shader reads no depth, but it shines toward the viewer.
	if (!has(s, "6000.") && !has(s, "shadingNormal"))
		return s;
	const auto angle = s.find("uniform vec4 angle;"), center = s.find("uniform vec3 center;");
	if (angle != std::string::npos && center != std::string::npos)
		s.insert(lineEnd(s, std::max(angle, center)), helpers);
	else
	{
		const auto at = lineEnd(s, s.find("out vec4 "));
		s.insert(at, std::string("uniform vec4 angle;\nuniform vec3 center;") + helpers);
	}

	// Positions on the screen.
	for (const char *space : {"", " "})
		for (const char *last : {"", " "})
			replace(s,
			        std::string("return vec4(screen*scale+pan,") + space +
			            "-(depth*angle.w+v.z*angle.z)/6000.," + last + "1.);",
			        "return lensClip(screen*scale+pan,depth*angle.w+v.z*angle.z);");
	replace(s, "gl_Position.z-=(outer ? .5 : float(kind))*.000001;",
	        "float lift=outer ? .5 : float(kind);\n    if (lens.w==0.) gl_Position.z-=lift*.000001;"
	        "\n    else gl_Position=lensPull(gl_Position,lift*.05);");
	replace(s, "gl_Position.z-=size/6000.;", "gl_Position=lensPull(gl_Position,size);");
	replace(s, "gl_Position.z-=.6*place.w/6000.;", "gl_Position=lensPull(gl_Position,.6*place.w);");
	replace(s, "gl_Position.z-=pull/6000.;", "gl_Position=lensPull(gl_Position,pull);");
	replace(s, "p.z-=1./6000.;", "p=lensPull(p,1.);");
	replace(s, "vec2 d=(b.xy-a.xy)*viewport", "vec2 d=(b.xy/b.w-a.xy/a.w)*viewport");
	replace(s, "vec2 line=(end.xy-start.xy)/scale;",
	        "vec2 line=(end.xy/end.w-start.xy/start.w)/scale;");
	replace(s, "heart=vec2(gl_Position.z*6000.,",
	        "heart=vec2(-lensNear(.5+.5*gl_Position.z/gl_Position.w),");

	// Places behind the pixels.
	replace(s, "vec2 s=((frag/viewport)*2.-1.-pan)/scale;\n    float z=-6000.*(2.*d-1.);",
	        "float z=lensNear(d);\n    vec2 s=(((frag/viewport)*2.-1.)*lensWidth(z)-pan)/scale;");
	replace(s, "vec4 clip=toClip(p);",
	        "vec4 clip=toClip(p);\n                if (clip.w<=0.) break;"
	        "\n                clip/=clip.w;");
	replace(s,
	        "v=((gl_FragCoord.xy/size)*2.-1.-pan)/scale;\n    float "
	        "z=-6000.*(texelFetch(sceneDepth,ivec2(gl_FragCoord.xy),0).r*2.-1.), near=",
	        "v;\n    float z=lensNear(texelFetch(sceneDepth,ivec2(gl_FragCoord.xy),0).r);\n    "
	        "v=(((gl_FragCoord.xy/size)*2.-1.)*lensWidth(z)-pan)/scale;\n    float near=");
	replace(s, "room=(scene-gl_FragCoord.z)*12000.;",
	        "room=lensNear(gl_FragCoord.z)-lensNear(scene);");
	replace(s, "gl_FragDepth=min(gl_FragCoord.z+behind*size/12000.,scene-.00001);",
	        "gl_FragDepth=min(lens.w==0. ? gl_FragCoord.z+behind*size/12000. : "
	        "1.-4./max(4.,4./max(1e-7,1.-gl_FragCoord.z)+behind*size),scene-.00001);");

	// The direction to the viewer.
	const bool vertex = has(s, "gl_Position");
	const std::string ahead = "vec3(angle.xy*angle.w,angle.z)";
	const auto after = s.find("vec3 lensEye(");
	auto rest = s.substr(after);
	replace(rest, ahead, vertex ? "lensEye(origin+point)" : "lensEye(world)");
	s.replace(after, std::string::npos, rest);

	std::string left = s;
	replace(left, helpers, "");
	replace(left, "behind*size/12000.", "");
	if (has(left, "6000.") || has(left, "12000."))
		throw std::runtime_error("the shaders of the battle have changed");
	return s;
}
} // namespace OpenApoc
