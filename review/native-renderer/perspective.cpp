#include "game/ui/tileview/battlerenderer.h"
#include <cairo.h>
#include <cmath>
#include <vector>
static OAPoint3 eye;
static float w, h, f = 490;
static int project(void *, const OAPoint3 *p, OAPoint2 *s)
{
	float d = eye.y - p->y;
	if (d < .1)
		return 0;
	*s = {w + f * (p->x - eye.x) / d, h + f * (eye.z - p->z) / d};
	return 1;
}
static int ray(void *, const OAPoint2 *p, OARay *r)
{
	*r = {eye, {eye.x + 100 * (p->x - w) / f, eye.y - 100, eye.z - 100 * (p->y - h) / f}};
	return 1;
}
static int draw(void *, const OABattleFrame *b, OATileImage *out)
{
	static std::vector<uint8_t> buf;
	buf.resize(b->width * b->height * 4);
	eye = {b->center.x, b->center.y + 9, float(b->level) + 2};
	w = b->width * .5f;
	h = b->height * .12f;
	auto surf = cairo_image_surface_create_for_data(buf.data(), CAIRO_FORMAT_ARGB32, b->width,
	                                                b->height, b->width * 4);
	auto c = cairo_create(surf);
	cairo_set_source_rgb(c, .15, .09, .05);
	cairo_paint(c);
	for (int i = 0; i < b->partCount; i++)
	{
		auto a = b->parts[i];
		if (a.z >= b->level || a.y + 1 >= eye.y - .1)
			continue;
		for (int j = 0; j < 4; j++)
		{
			OAPoint3 p = {float(a.x + (j == 1 || j == 2)), float(a.y + (j >= 2)), float(a.z)};
			OAPoint2 s;
			project(nullptr, &p, &s);
			cairo_line_to(c, s.x, s.y);
		}
		cairo_close_path(c);
		cairo_set_source_rgb(c, .27, .18, .09);
		cairo_fill_preserve(c);
		cairo_set_source_rgb(c, .65, .49, .24);
		cairo_stroke(c);
	}
	for (int i = 0; i < b->unitCount; i++)
	{
		auto a = b->units[i].position;
		OAPoint3 p = {a[0] / 24, a[1] / 24, a[2] / 20};
		OAPoint2 s;
		if (!project(nullptr, &p, &s))
			continue;
		float scale = f / (eye.y - p.y);
		cairo_set_source_rgb(c, .32, .73, 1);
		cairo_set_line_width(c, .29 * scale);
		cairo_move_to(c, s.x, s.y);
		cairo_line_to(c, s.x, s.y - .61 * scale);
		cairo_stroke(c);
		cairo_arc(c, s.x, s.y - .8 * scale, .13 * scale, 0, 6.29);
		cairo_fill(c);
	}
	cairo_set_source_rgb(c, 1, 1, 1);
	cairo_set_font_size(c, 16);
	cairo_move_to(c, 24, 56);
	cairo_show_text(c, "PERSPECTIVE TEST   /   visible map parts and units");
	cairo_destroy(c);
	cairo_surface_destroy(surf);
	*out = {buf.data(), b->width, b->height};
	return 1;
}
extern "C" const OABattleRendererV3 *openapoc_battle_renderer_v3()
{
	static OABattleRendererV3 api = {sizeof(OABattleFrame),
	                                 sizeof(OABattleUnit),
	                                 [](const char *) -> void * { return &eye; },
	                                 [](void *) {},
	                                 draw,
	                                 {nullptr, project, ray,
	                                  [](void *, const OAPoint2 *p, OAPoint2 *t)
	                                  {
		                                  *t = {p->x * 9 / f, p->y * 9 / f};
		                                  return 1;
	                                  }}};
	return &api;
}
