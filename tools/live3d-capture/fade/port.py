import pathlib,re
def edit(f,*pairs):
    p=pathlib.Path(f); s=p.read_text()
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a); s=s.replace(a,b)
    p.write_text(s)
T='game/ui/tileview/'
edit(T+'tilerenderer.h',('''	typedef struct OASceneFrame
	{
		OACityFrame city; // originX and originY are unused
		// Orthographic. 45, 30 and sqrt(2) reproduce the classic projection. The city keeps
		// its full height from every angle, whatever it hides.
		double yaw, pitch, scale, center[3];
''','''	// A model of the city that is transparent, because it hides what the view follows.
	typedef struct OAFade
	{
		int32_t number; // where it stands, see OASceneFrame::faded
		float opacity;
	} OAFade;

	typedef struct OASceneFrame
	{
		OACityFrame city; // originX and originY are unused
		// Orthographic. 45, 30 and sqrt(2) reproduce the classic projection. The city keeps
		// its full height from every angle, whatever it hides.
		double yaw, pitch, scale, center[3];
		// 100 x 100 x 10 like the layout: which of these models each part belongs to, or zero.
		// Null when there are none. The farthest from the viewer comes first. Only their outer
		// surface shows, never the inside.
		const uint8_t *faded;
		const OAFade *fades;
		int32_t fadeCount;
'''))
edit(T+'tileplugin.h',('#include "game/ui/tileview/cityinput.h"\n','#include "game/ui/tileview/cityfade.h"\n#include "game/ui/tileview/cityinput.h"\n'),
('	CityInput input;\n','	CityInput input;\n	CityFade fade;\n'),
('lights = 0, falling = 0;','lights = 0, falling = 0, faded = 0;'),
('		const Palette &day, &dusk;\n','		const Palette &day, &dusk;\n		// The place on the map that nothing may hide, or null. See CityFade.\n		const Vec3<float> *subject;\n'),
('const SceneLook &look, SceneCount &count);\n','const SceneLook &look, SceneCount &count);\n	// Whether a click goes through this part, which the last scene showed as faded.\n	bool open(Vec3<int> part) const { return fade.open(part); }\n'))
edit(T+'tileplugin.cpp',('''	count.lights = int(lights.size());
	const auto bytes''','''	count.lights = int(lights.size());
	std::vector<int> falling;
	for (const auto &object : objects)
		if (object.cell)
			falling.push_back(object.cell);
	Vec3<double> subject{};
	if (look.subject)
		subject = Vec3<double>((*look.subject - border) * tile);
	fade.update(input, camera, look.subject ? &subject : nullptr, falling);
	count.faded = int(fade.list().size());
	const auto bytes'''),
('''	                   {camera.center.x, camera.center.y, camera.center.z},
	                   objects.data(),''','''	                   {camera.center.x, camera.center.y, camera.center.z},
	                   fade.where(),
	                   fade.list().data(),
	                   int(fade.list().size()),
	                   objects.data(),'''))
edit(T+'citytileview.cpp',('''				scene3d = tilePlugin->scene(
				    r, state, dpySize, camera, *pal,
				    {dynamicLight, weather, *day_palette, *twilight_palette}, sceneCount);
''','''				Vec3<float> place;
				if (subject && subject->tileObject)
					place = subject->tileObject->getDrawCenter();
				scene3d =
				    tilePlugin->scene(r, state, dpySize, camera, *pal,
				                      {dynamicLight, weather, *day_palette, *twilight_palette,
				                       subject && subject->tileObject ? &place : nullptr},
				                      sceneCount);
'''))
edit(T+'tileview.h',('	// The camera in voxels, centered','''	// The next stretch of this line, from 0 to 1, without the models that have faded.
	std::pair<float, float> solid(Vec3<float> start, Vec3<float> way, float from, float to) const;
	// The camera in voxels, centered'''))
edit(T+'cityfade.h',('// While the 3D view follows a vehicle nothing is lowered. Whatever stands','// While the 3D view follows a vehicle, whatever stands'),
('// the vehicle turns transparent as a whole model instead, and','// the vehicle turns transparent as a whole model, and'))
edit(T+'citygl.h',('#include "game/ui/tileview/citymesh.h"\n','#include "game/ui/tileview/citymesh.h"\n#include "game/ui/tileview/tilerenderer.h"\n'),
('		const std::vector<Falling> *falling = nullptr;\n','		const std::vector<Falling> *falling = nullptr;\n		// With `gone`: OASceneFrame::faded and its fades.\n		const uint8_t *faded = nullptr;\n		const std::vector<OAFade> *fades = nullptr;\n'))
edit('tests/test_city_explorer.cpp') 
# plugin.cpp: owners and cover from the old branch
import subprocess
old=subprocess.check_output(['git','show','3974a4f03:'+T+'live3d/plugin.cpp'],text=True)
p=pathlib.Path(T+'live3d/plugin.cpp'); s=p.read_text()
cut=lambda t:(t.index('std::vector<int> owners('),t.index('// A built city and what'))
a,b=cut(old); c,d=cut(s); s=s[:c]+old[a:b]+s[d:]; p.write_text(s)
edit(T+'live3d/plugin.cpp',('''		for (int i = 0; i < frame.lightCount; i++)
		{
			const auto &light = frame.lights[i];
''','''		for (int i = 0; i < frame.fadeCount; i++)
			all.insert(all.end(), {double(frame.fades[i].number), frame.fades[i].opacity});
		for (int i = 0; i < frame.lightCount; i++)
		{
			const auto &light = frame.lights[i];
'''),('		bool drawn = false;\n','		const std::vector<OAFade> fades(frame.fades, frame.fades + frame.fadeCount);\n		bool drawn = false;\n'),
('&gone, &city->owner, &falling})','&gone, &city->owner, &falling, frame.faded, &fades})'))
