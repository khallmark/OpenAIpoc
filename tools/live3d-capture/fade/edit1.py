import re
def sub(p,pairs):
    s=open(p).read()
    for a,b,*n in pairs:
        assert a in s,(p,a[:70])
        s=s.replace(a,b) if n else s.replace(a,b,1)
    open(p,'w').write(s)
T='game/ui/tileview/'
sub(T+'tilerenderer.h',[('''		float facing;      // radians clockwise from north
''','''		int32_t road;      // drives on the city's surface, which the renderer may follow
		float facing;      // radians clockwise from north
''')])
sub(T+'tileplugin.cpp',[('''		object->facing = v->facing;
''','''		object->road = v->type->isGround();
		object->facing = v->facing;
''')])
sub(T+'tileview.h',[
('''	Vec2<int> getScreenOffset() const;
''','''	Vec2<int> getScreenOffset() const;
	// The same without rounding in the 3D view, which moves by less than a pixel.
	Vec2<float> viewOffset() const;
'''),
('Vec2<T>{this->getScreenOffset()}','Vec2<T>{this->viewOffset()}',1)])
sub(T+'tileview.cpp',[('''void TileView::setScreenCenterTile(Vec3<float> center)
''','''Vec2<float> TileView::viewOffset() const
{
	if (!scene3d)
		return Vec2<float>{getScreenOffset()};
	return Vec2<float>{dpySize / 2} - this->tileToScreenCoords(this->centerPos);
}

void TileView::setScreenCenterTile(Vec3<float> center)
'''),
('screen - Vec2<float>{this->getScreenOffset()}','screen - this->viewOffset()')])
sub(T+'citytileview.cpp',[
('Vec2<float>(zoomAt - this->getScreenOffset())','Vec2<float>(zoomAt) - this->viewOffset()'),
('''				// Undo the projection's rounding to whole pixels, so that the picture and
				// everything placed over it use the same camera.
				auto camera''','''				auto camera'''),
('''	int vehiclesDrawn = 0;
''','''	// The vehicle glides between two simulation steps, so the 3D view follows what is drawn.
	if (scene3d && followed && followed->tileObject)
		centerPos = followed->tileObject->getDrawCenter();

	int vehiclesDrawn = 0;
''')])
sub(T+'citytileview.h',[('''	// Input for the 3D view''','''	// Input for the 3D view''')])
s=open(T+'cityview.cpp').read()
i=s.index("	// If we have 'follow vehicle' enabled"); j=s.index('	// Store screen center for serialisation',i)
b=s[i:j]
b=b.replace("	if (this->followVehicle &&","	followed = nullptr;\n	if (this->followVehicle &&",1)
b=b.replace("this->setScreenCenterTile(v->position);","this->setScreenCenterTile(v->position);\n@followed = v;")
b=b.replace("this->setScreenCenterTile(a->currentVehicle->position);","this->setScreenCenterTile(a->currentVehicle->position);\n@followed = a->currentVehicle;")
out=[]
for l in b.split('\n'):
    if l.startswith('@'): l=re.match(r'\t*',out[-1]).group()+l[1:]
    out.append(l)
s=s[:i]+'\n'.join(out)+s[j:]
open(T+'cityview.cpp','w').write(s)
# renderer module
L=T+'live3d/'
sub(L+'fleet.h',[
('#include "game/ui/tileview/citymesh.h"\n','#include "game/ui/tileview/citylight.h"\n'),
('''// Vehicles, their equipment''','''// The upward faces of the drawn city, to set wheels on. The ramps and bridges that the
// player sees are smoother than the blocks which the game drives on.
class Ground
{
  public:
	explicit Ground(const CityMesh &mesh);
	// The highest one within reach of a wheel at this height.
	std::optional<float> height(Vec3<double> point) const;

  private:
	const std::vector<City3D::Instance> &items;
	std::vector<std::vector<int>> cells; // instances over each tile
};

// Vehicles, their equipment'''),
('#include <map>\n','#include <map>\n#include <optional>\n'),
('''	bool draw(OASceneFrame &frame);
''','''	// The camera is the city's. Without a light, use the viewer's fixed one.
	bool draw(OASceneFrame &frame, const CityCamera &camera, const CityLight *light,
	          const Ground &ground);
'''),
('''	bool assemble(const OASceneObject &object, double scale, std::vector<Piece> &pieces);
''','''	bool assemble(const OASceneObject &object, double scale, const Ground &ground,
	              std::vector<Piece> &pieces, glm::vec3 &floor);
	void setLight(const OASceneFrame &frame, const CityLight *light);
''')])
sub(L+'fleet.cpp',[
('''void setCamera(GLuint program, const OASceneFrame &frame)
{
	const double yaw = frame.yaw * City3D::pi / 180, pitch = frame.pitch * City3D::pi / 180;
	glUseProgram(program);
	glUniform3f(at(program, "toSun"), -1, .5, 1);
	glUniform1f(at(program, "evening"), -1);
	glUniform3f(at(program, "center"), frame.center[0], frame.center[1], frame.center[2]);
''','''void setCamera(GLuint program, const OASceneFrame &frame, const CityCamera &camera,
               const CityLight *light)
{
	const double yaw = frame.yaw * City3D::pi / 180, pitch = frame.pitch * City3D::pi / 180;
	const auto toSun = light ? light->toSun : Vec3<float>{-1, .5, 1};
	const auto shadow = light ? light->shadow : Vec3<float>{0, 0, 0};
	glUseProgram(program);
	glUniform3f(at(program, "toSun"), toSun.x, toSun.y, toSun.z);
	glUniform1f(at(program, "evening"), light ? light->direction * light->direction : -1);
	glUniform3f(at(program, "localShadow"), shadow.x, shadow.y, shadow.z);
	glUniform3f(at(program, "center"), camera.center.x, camera.center.y, camera.center.z);
'''),
('''} // namespace

Fleet::Fleet(''','''} // namespace

Ground::Ground(const CityMesh &mesh) : items(mesh.scene.instances), cells(10000)
{
	for (size_t i = 0; i < items.size(); i++)
	{
		const auto &item = items[i];
		const auto cell = [&](double v) { return clamp(int(std::floor(v / 32)), 0, 99); };
		for (int y = cell(item.center.y - item.radius); y <= cell(item.center.y + item.radius); y++)
			for (int x = cell(item.center.x - item.radius); x <= cell(item.center.x + item.radius);
			     x++)
				cells[y * 100 + x].push_back(int(i));
	}
}

std::optional<float> Ground::height(Vec3<double> point) const
{
	std::optional<float> best;
	if (point.x < 0 || point.y < 0 || point.x >= 3200 || point.y >= 3200)
		return best;
	for (int i : cells[int(point.y) / 32 * 100 + int(point.x) / 32])
	{
		const auto &item = items[i];
		// Into the shape's own axes, so that only the face that is hit needs turning.
		const auto flat = City3D::turn(point.x - item.center.x, point.y - item.center.y,
		                               4 - (item.rotation & 3));
		for (const auto &quad : item.model->quads)
			for (int j : {1, 2})
			{
				const auto &a = quad.points[0];
				const auto b = quad.points[j] - a, c = quad.points[j + 1] - a;
				const double area = b.x * c.y - b.y * c.x;
				const auto normal = glm::cross(b, c);
				// Steeper than a ramp is a kerb or a wall.
				if (std::abs(area) < 1e-6 || std::abs(area) < .7 * glm::length(normal))
					continue;
				const double x = flat.x - a.x, y = flat.y - a.y;
				const double u = (x * c.y - y * c.x) / area, v = (b.x * y - b.y * x) / area;
				if (u < -1e-6 || v < -1e-6 || u + v > 1 + 1e-6)
					continue;
				const double z = item.center.z + a.z + u * b.z + v * c.z;
				if (z > point.z - 12 && z < point.z + 10 && (!best || z > *best))
					best = float(z);
			}
	}
	return best;
}

Fleet::Fleet('''),
('''	// The light of the viewer's city, see craft.js.
	glUniform3f(at(surface, "sun"), -.539, .27, .798);
	glUniform3f(at(surface, "sunColor"), 1.8, 1.7, 1.55);
	glUniform3f(at(surface, "sky"), .34, .4, .48);
	glUniform3f(at(surface, "ground"), .12, .115, .11);
	glUniform3f(at(surface, "squash"), 1, 1, sqrt(2. / 3));
''','''	glUniform3f(at(surface, "squash"), 1, 1, sqrt(2. / 3));
'''),
('''bool Fleet::assemble(const OASceneObject &object, double scale, std::vector<Piece> &pieces)
''','''// The floor under it is a plane: slopes along X and Y, and the height at the map's corner.
bool Fleet::assemble(const OASceneObject &object, double scale, const Ground &ground,
                     std::vector<Piece> &pieces, glm::vec3 &floor)
'''),
('''	const float b = cos(object.pitch), t = sin(object.pitch), r = sqrt(1.5f);
	float z = object.position[2];
	if (object.shadow >= 0)
		z = std::max(z, object.shadow + .4f - hull->lowest * r);
''','''	const float r = sqrt(1.5f);
	float z = object.position[2], pitch = object.pitch, under = object.shadow;
	floor = {0, 0, under};
	if (object.road)
	{
		// Stand on what is drawn below the front and the back.
		constexpr double reach = 6;
		const Vec3<double> middle{object.position[0], object.position[1], z},
		    ahead{-v * reach, u * reach, 0};
		const auto front = ground.height(middle + ahead), back = ground.height(middle - ahead),
		           here = ground.height(middle);
		if (front && back)
		{
			const float slope = (*front - *back) / float(2 * reach);
			under = (*front + *back) / 2;
			// Over a crest the middle carries the car.
			if (here)
				under = std::max(under, *here);
			pitch = std::atan2(slope / r, 1.f);
			floor = {-v * slope, u * slope, 0};
			floor.z = under - floor.x * object.position[0] - floor.y * object.position[1];
		}
		else if (here)
			floor.z = under = *here;
	}
	if (under >= 0)
		z = std::max(object.road ? 0.f : z, under + .4f - hull->lowest * r);
	const float b = cos(pitch), t = sin(pitch);
'''),
('''bool Fleet::draw(OASceneFrame &frame)
{
''','''void Fleet::setLight(const OASceneFrame &frame, const CityLight *light)
{
	// The fixed light of the viewer's city, or what craftLight() makes of the scene's. See
	// craft.js.
	Vec3<float> sun{-.539, .27, .798}, sunColor{1.8, 1.7, 1.55}, sky{.34, .4, .48},
	    ground{.12, .115, .11};
	if (light)
	{
		const auto linear = [](Vec3<float> c)
		{ return Vec3<float>{std::pow(c.x, 2.2f), std::pow(c.y, 2.2f), std::pow(c.z, 2.2f)}; };
		sun = light->sun;
		sky = linear(light->sky);
		sunColor = linear(light->sky + light->sunColor) - sky;
		ground = sky * .38f + Vec3<float>{.075, .058, .036} * light->night;
		CityGL::nearby(surface, *light);
	}
	else
		glUniform1i(at(surface, "nearbyCount"), 0);
	for (auto [name, value] : {std::pair{"sun", sun}, {"sunColor", sunColor}, {"sky", sky},
	                           {"ground", ground}})
		glUniform3f(at(surface, name), value.x, value.y, value.z);
	glUniform1i(at(surface, "staged"), light != nullptr);
	glUniform1i(at(surface, "dusk"), !light && frame.city.dusk);
	glUniform1f(at(surface, "night"), light ? light->night : 0);
	glUniform1f(at(surface, "wet"), light && light->wet);
	glUniform3f(at(surface, "focus"), frame.center[0], frame.center[1], frame.center[2]);
}

bool Fleet::draw(OASceneFrame &frame, const CityCamera &camera, const CityLight *light,
                 const Ground &ground)
{
'''),
('std::vector<std::pair<size_t, float>> shadows; // one past each craft\'s last piece, and height',
 '// One past each craft\'s last piece, and the plane below it.\n	std::vector<std::pair<size_t, glm::vec3>> shadows;'),
('''		if (assemble(object, frame.scale, pieces))
''','''		glm::vec3 floor;
		if (assemble(object, frame.scale, ground, pieces, floor))
'''),
('shadows.emplace_back(pieces.size(), object.shadow);','if (object.shadow < 0 && !object.road)\n				floor.z = NAN;\n			shadows.emplace_back(pieces.size(), floor);'),
('	setCamera(surface, frame);','	setCamera(surface, frame, camera, light);\n	setLight(frame, light);'),
('	glUniform1i(at(surface, "dusk"), frame.city.dusk);\n',''),
('	setCamera(flat, frame);','''	// Shadows and pictures leave the shapes below them as they are.
	const GLenum colourOnly[] = {GL_COLOR_ATTACHMENT0, GL_NONE};
	if (light)
		glDrawBuffers(2, colourOnly);
	setCamera(flat, frame, camera, light);'''),
('0, 0, 0, frame.city.dusk ? .25f : .38f','0, 0, 0,\n	            light            ? .42f - .2f * light->night\n	            : frame.city.dusk ? .25f\n	                              : .38f'),
('for (auto [end, height] : shadows)','for (auto [end, floor] : shadows)'),
('glUniform1f(at(flat, "ground"), height);','glUniform3fv(at(flat, "ground"), 1, glm::value_ptr(floor));'),
('if (height < 0)','if (std::isnan(floor.z))'),
('#include "game/ui/tileview/explorergl.h"\n','#include "game/ui/tileview/citygl.h"\n#include "game/ui/tileview/explorergl.h"\n'),
])
sub('tools/bake_viewer_shaders.mjs',[
('uniform float ground;','uniform vec3 ground; // slopes along X and Y, and the height at the origin'),
(''' float drop=max(0.,p.z-ground);''',''' float drop=max(0.,(p.z-dot(ground.xy,p.xy)-ground.z)/max(.2,1.-dot(ground.xy,toSun.xy)));'''),
])
s=open('tools/bake_viewer_shaders.mjs').read()
m=re.search(r" gl_Position=project\(vec3\(p\.xy-drop\*toSun\.xy,ground\+\.4\)\);",s); assert m
s=s.replace(m.group(),''' vec2 foot=p.xy-drop*toSun.xy;
 gl_Position=project(vec3(foot,dot(ground.xy,foot)+ground.z+.4));''')
open('tools/bake_viewer_shaders.mjs','w').write(s)
# plugin
sub(L+'plugin.cpp',[
('#include "game/ui/tileview/live3d/fleet.h"\n','#include "game/ui/tileview/live3d/air.h"\n#include "game/ui/tileview/live3d/fleet.h"\n'),
('''struct View
{
''','''// A built city and what is worked out from it.
struct City
{
	CityMesh mesh;
	up<CityLightMap> light;
	up<Ground> ground;
};

struct View
{
'''),
('''	up<CityMesh> mesh;
''','''	std::vector<Colour> day, dusk;
	up<City> city;
'''),
('''	up<Fleet> fleet;
	// Only the worker touches a mesh''','''	up<Fleet> fleet;
	up<Air> air;
	// Only the worker touches a city'''),
('std::future<up<CityMesh>> pending','std::future<up<City>> pending'),
('bool ready(const OACityFrame &city)\n','bool ready(const OASceneFrame &frame)\n'),
('''		if (requested.empty() ||''','''		const auto &city = frame.city;
		if (requested.empty() ||'''),
('''				lots.assign(city.lots, city.lots + city.lotCount * 4);
''','''				lots.assign(city.lots, city.lots + city.lotCount * 4);
				day.resize(256);
				dusk.resize(256);
				std::memcpy(day.data(), frame.dayPalette, 256 * 4);
				std::memcpy(dusk.data(), frame.duskPalette, 256 * 4);
'''),
('''				                     auto next = mkup<CityMesh>();
				                     loadCityTiles(*next, tiles.data(), lots.data(),
				                                   int(lots.size() / 4));
				                     next->layout = layout;
				                     next->build();
''','''				                     auto next = mkup<City>();
				                     auto &mesh = next->mesh;
				                     loadCityTiles(mesh, tiles.data(), lots.data(),
				                                   int(lots.size() / 4));
				                     mesh.layout = layout;
				                     mesh.build();
				                     next->light = mkup<CityLightMap>(mesh, day, dusk);
				                     next->ground = mkup<Ground>(mesh);
'''),
('			mesh = pending.get();','			this->city = pending.get();'),
('			// Both keep','			// They keep'),
('''/models.dat");
''','''/models.dat");
			air = mkup<Air>();
'''),
('return mesh && !failed;','return this->city && !failed;'),
('!ready(frame.city)','!ready(frame)'),
('''		const auto &city = frame.city;
		const Vec2<int> size{city.width, city.height};''','''		const auto &view = frame.city;
		const Vec2<int> size{view.width, view.height};'''),
('''		camera.center = {frame.center[0], frame.center[1], frame.center[2]};
''','''		const Vec3<double> focus{frame.center[0], frame.center[1], frame.center[2]};
		// The renderer clips 5000 units before the center. Moving the center along the
		// view does not change the picture otherwise.
		camera.center = focus + camera.toward() * (frame.cut - 5000);
		CityLight light;
		const bool dynamic = frame.dynamic;
		if (dynamic)
		{
			light = CityLight::at(frame.hour, frame.weather != OA_CLEAR);
			for (int i = 0; i < frame.lightCount; i++)
			{
				const auto &shot = frame.lights[i];
				const auto point = [](const float *v) { return Vec3<float>{v[0], v[1], v[2]}; };
				light.sources.push_back(
				    {point(shot.position), point(shot.tail), shot.radius, point(shot.color), 1});
			}
		}
'''),
('''		std::memcpy(palette.data(), city.palette, 252 * 4);''','''		std::memcpy(palette.data(), dynamic ? frame.dayPalette : view.palette, 252 * 4);'''),
('[&] { drawn = fleet->draw(frame); };','''[&]
		{ drawn = fleet->draw(frame, camera, dynamic ? &light : nullptr, *city->ground); };
		bool finished = true;
		const std::function<void(const std::array<unsigned, 3> &)> finish =
		    [&](const std::array<unsigned, 3> &targets)
		{ finished = air->draw(targets, camera, frame, light, *city->light); };'''),
('''		if (!gpu->render(*mesh, camera, size, palette, pixels.data(),
		                 {CityMesh::Style::Upscaled, true, bool(city.dusk), nullptr, &objects}) ||
		    !drawn)''','''		if (!gpu->render(city->mesh, camera, size, palette, pixels.data(),
		                 {CityMesh::Style::Upscaled, true, !dynamic && view.dusk, nullptr, &objects,
		                  dynamic ? &light : nullptr, city->light.get(), focus, &finish}) ||
		    !drawn || !finished)'''),
])
