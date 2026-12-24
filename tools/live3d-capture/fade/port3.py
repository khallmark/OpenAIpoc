exec(open('.amp/in/orb-backup/port.py').read().split("T='game")[0]); T='game/ui/tileview/'
edit(T+'citygl.cpp',
('''		int first, count;
		double low = 0, high = 160;
	};
	std::vector<Batch> chunks, instances;
''','''		int first, count;
		double low = 0, high = 160;
		int rest = -1, left = 0; // see separate()
	};
	std::vector<Batch> chunks, instances;
	std::vector<GLuint> faces;  // the indices of the tiles' own faces
	std::vector<int> faceCells; // and the part that each belongs to
'''),
('''		std::vector<GLuint> indices;
		vertices.reserve(mesh.faces.size() * 4);
''','''		auto &indices = faces;
		indices.clear();
		faceCells.clear();
		vertices.reserve(mesh.faces.size() * 4);
'''),
('''				indices.insert(indices.end(), {base, a, b, b, a, base + 3});
''','''				indices.insert(indices.end(), {base, a, b, b, a, base + 3});
				faceCells.push_back(f.cell.x + f.cell.y * 100 + f.cell.z * 10000);
'''),
('''		for (bool custom : {false, true})
		{
			if (custom && reference)
				break;
			glBindVertexArray(custom ? detail : 0);
			glUniform1i(uniform("detail"), custom);
			if (cells)
			{
				glActiveTexture(GL_TEXTURE8);
				glBindTexture(GL_TEXTURE_3D, (*cells)[custom]);
				glActiveTexture(GL_TEXTURE0);
			}
			if (!custom && camera)
				glEnable(GL_CULL_FACE);
			else
				glDisable(GL_CULL_FACE);
''','''		for (bool custom : {false, true})
		{
			if (custom && reference)
				break;
			source(custom, camera);
'''),
('''				if (!visible(batch))
					continue;
				// Vertices''','''				if (!visible(batch))
					continue;
				if (apart && batch.rest >= 0)
				{
					flush();
					drawApart(custom, {batch.rest, batch.left});
					continue;
				}
				// Vertices'''),
('''	void draw(const CityCamera *camera = nullptr, bool reference = false,
''','''	// Draw the tiles' own faces next, or the hand-made surfaces.
	void source(bool custom, bool cull)
	{
		glBindVertexArray(custom ? detail : 0);
		glUniform1i(uniform("detail"), custom);
		if (cells)
		{
			glActiveTexture(GL_TEXTURE8);
			glBindTexture(GL_TEXTURE_3D, (*cells)[custom]);
			glActiveTexture(GL_TEXTURE0);
		}
		if (!custom && cull)
			glEnable(GL_CULL_FACE);
		else
			glDisable(GL_CULL_FACE);
	}

	// Some of the city's triangles in an order of their own, see separate().
	struct Run
	{
		int first = 0, count = 0;
	};
	std::array<GLuint, 2> apartIndices{};
	bool apart = false; // draw() leaves out what fades
	void drawApart(bool custom, Run run) const
	{
		if (!run.count)
			return;
		glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, apartIndices[custom]);
		glDrawElements(GL_TRIANGLES, run.count, GL_UNSIGNED_INT,
		               reinterpret_cast<void *>(run.first * sizeof(GLuint)));
		if (!custom)
			glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, buffers[1]);
	}

	void draw(const CityCamera *camera = nullptr, bool reference = false,
'''),
('''	GLuint nearest = 0, keep = 0, keepDepth = 0;
''','''	GLuint nearest = 0, solid = 0, keep = 0, keepDepth = 0;
'''),
('''	// Leave out the cells that are gone. Returns whether that changed.
	std::vector<uint8_t> gone;
	bool pierce(const std::vector<uint8_t> &now, const std::vector<int> &owner,
	            const std::vector<Falling> &falling)
	{
		const bool any = std::find(now.begin(), now.end(), 2) != now.end();
		const bool changed = now != gone;
		if (changed)
		{
			if (any)
				upload(goneCells, now, owner);
			glUseProgram(nearest);
			glUniform1i(glGetUniformLocation(nearest, "pierced"), any);
			glUseProgram(program);
			gone = now;
		}
''','''	// Leave out the cells that are gone, and the models that fade. Returns whether that changed.
	std::vector<uint8_t> gone, faded;
	bool pierced = false;
	bool pierce(const std::vector<uint8_t> &now, const std::vector<int> &owner,
	            const std::vector<Falling> &falling, const uint8_t *hazy)
	{
		const bool any = std::find(now.begin(), now.end(), 2) != now.end();
		std::vector<uint8_t> haze;
		if (hazy)
			haze.assign(hazy, hazy + now.size());
		const bool changed = now != gone || haze != faded;
		if (changed)
		{
			gone = now;
			faded = std::move(haze);
			pierced = any;
			auto values = gone;
			for (size_t i = 0; i < faded.size(); i++)
				if (faded[i] && values[i] == 1)
					values[i] = 3;
			if (any || hazy)
				upload(goneCells, values, owner);
			separate(owner);
		}
'''),
('''	// Draw parts of the city some way below where they stood.
	void fall(''','''	// Sort out the triangles of the models that fade, so that each can be drawn by itself and
	// the city without them. A hand-made shape fades as a whole if most of it belongs to one.
	std::map<int, std::array<Run, 2>> hazeRuns;
	void separate(const std::vector<int> &owner)
	{
		hazeRuns.clear();
		for (auto *batches : {&chunks, &instances})
			for (auto &batch : *batches)
				batch.rest = -1;
		if (faded.empty())
			return;
		std::vector<bool> columns(10000);
		for (int i = 0; i < 100000; i++)
			if (faded[i])
				columns[i % 10000] = true;
		std::array<std::vector<GLuint>, 2> rest;
		std::array<std::map<int, std::vector<GLuint>>, 2> models;
		// Two triangles each, and the number of the model that they fade with.
		const auto split =
		    [&](bool custom, Batch &batch, const std::vector<int> &numbers, const auto &index)
		{
			if (std::none_of(numbers.begin(), numbers.end(), [](int n) { return n > 0; }))
				return;
			batch.rest = int(rest[custom].size());
			for (int i = 0; i < batch.count; i++)
			{
				const int number = numbers[i / 6];
				(number > 0 ? models[custom][number] : rest[custom])
				    .push_back(index(batch.first + i));
			}
			batch.left = int(rest[custom].size()) - batch.rest;
		};
		std::vector<int> numbers;
		for (auto &batch : chunks)
		{
			numbers.clear();
			for (int i = 0; i < batch.count; i += 6)
			{
				const int cell = faceCells[(batch.first + i) / 6];
				numbers.push_back(gone[cell] == 1 ? faded[cell] : 0);
			}
			split(false, batch, numbers, [&](int i) { return faces[i]; });
		}
		for (size_t n = 0; n < instances.size(); n++)
		{
			const auto &item = city->scene.instances[n];
			bool near = false;
			const auto tile = [](double v) { return clamp(int(std::floor(v / 32)), 0, 99); };
			for (int y = tile(item.center.y - item.radius); y <= tile(item.center.y + item.radius);
			     y++)
				for (int x = tile(item.center.x - item.radius);
				     x <= tile(item.center.x + item.radius); x++)
					near = near || columns[x + y * 100];
			if (!near)
				continue;
			// A shape within one tile belongs to that tile.
			double reach = 0;
			for (const auto &q : item.model->quads)
				for (const auto &p : q.points)
					reach = std::max({reach, std::abs(p.x), std::abs(p.y)});
			const bool narrow = reach < 17.5 && std::abs(std::fmod(item.center.x, 32) - 16) < .1 &&
			                    std::abs(std::fmod(item.center.y, 32) - 16) < .1;
			std::vector<int> cells; // where each surface is, or -1 for no part of the city
			std::map<int, int> votes;
			for (const auto &q : item.model->quads)
			{
				Point at{0, 0, 0};
				for (const auto &p : q.points)
					at += item.world(p) * .25;
				const double inward = narrow ? 32 : 4;
				at.x += clamp(item.center.x - at.x, -inward, inward);
				at.y += clamp(item.center.y - at.y, -inward, inward);
				cells.push_back(-1);
				// The part below the surface, or else the one above it.
				for (double z : {std::max(at.z - .5, item.center.z + .01), at.z + .5})
				{
					const int cell = tile(at.x) + tile(at.y) * 100 +
					                 clamp(int(std::floor(z / 16)), 0, 9) * 10000;
					if (owner[cell] < 0 || !gone[owner[cell]])
						continue;
					cells.back() = cell;
					if (gone[owner[cell]] == 1)
						votes[faded[owner[cell]]]++;
					break;
				}
			}
			const auto most = std::max_element(votes.begin(), votes.end(), [](auto &a, auto &b)
			                                   { return a.second < b.second; });
			const int whole = most == votes.end() ? 0 : most->first;
			numbers.clear();
			for (int cell : cells)
			{
				const int part = cell < 0 ? -1 : owner[cell];
				const int own = part >= 0 && (whole || part == cell) ? faded[part] : 0;
				numbers.push_back(part >= 0 && gone[part] == 2 ? 0 : own ? own : whole);
			}
			split(true, instances[n], numbers, [](int i) { return GLuint(i); });
		}
		for (bool custom : {false, true})
		{
			auto indices = std::move(rest[custom]);
			for (const auto &[number, triangles] : models[custom])
			{
				hazeRuns[number][custom] = {int(indices.size()), int(triangles.size())};
				indices.insert(indices.end(), triangles.begin(), triangles.end());
			}
			// The hand-made surfaces have no indices of their own, the faces do.
			glBindVertexArray(custom ? detail : 0);
			buffer(GL_ELEMENT_ARRAY_BUFFER, apartIndices[custom], indices);
			if (!custom)
				glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, buffers[1]);
		}
		glBindVertexArray(0);
	}

	// Draw parts of the city some way below where they stood.
	void fall('''),
('''	void lay(const CityCamera &camera, const Area *part = nullptr)
	{
		glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT | GL_STENCIL_BUFFER_BIT);
		glUseProgram(nearest);
		look(nearest, camera, viewport, false);
		const auto toward = camera.toward();
		glUniform3f(glGetUniformLocation(nearest, "toward"), toward.x, toward.y, toward.z);
		std::swap(program, nearest);
		glColorMask(GL_FALSE, GL_FALSE, GL_FALSE, GL_FALSE);
		cells = goneCells[0] ? &goneCells : nullptr;
		draw(&camera, false, nullptr, 0, nullptr, part);
		cells = nullptr;
		glColorMask(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE);
		std::swap(program, nearest);
		glUseProgram(program);
''','''	void lay(const CityCamera &camera, const Area *part = nullptr)
	{
		glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT | GL_STENCIL_BUFFER_BIT);
		apart = !faded.empty();
		auto &depth = depthOnly(camera);
		beginDepth(depth);
		draw(&camera, false, nullptr, 0, nullptr, part);
		endDepth(depth);
		glUniform1i(uniform("parted"), apart);
'''),
('''		draw(&camera, false, nullptr, 0, nullptr, part);
		glDisable(GL_STENCIL_TEST);
		glDepthFunc(GL_LESS);
	}
''','''		draw(&camera, false, nullptr, 0, nullptr, part);
		glUniform1i(uniform("parted"), false);
		apart = false;
		glDisable(GL_STENCIL_TEST);
		glDepthFunc(GL_LESS);
	}
'''),
('''	// Find the nearest surface of each pixel first, so''','''	// The program that only finds the nearest surface. It is much faster when nothing is gone:
	// the GPU then never has to run a shader to know what a pixel shows.
	GLuint &depthOnly(const CityCamera &camera)
	{
		auto &depth = pierced ? nearest : solid;
		glUseProgram(depth);
		look(depth, camera, viewport, false);
		const auto toward = camera.toward();
		glUniform3f(glGetUniformLocation(depth, "toward"), toward.x, toward.y, toward.z);
		glUseProgram(program);
		return depth;
	}
	void beginDepth(GLuint &depth)
	{
		glUseProgram(depth);
		std::swap(program, depth);
		glColorMask(GL_FALSE, GL_FALSE, GL_FALSE, GL_FALSE);
		cells = goneCells[0] ? &goneCells : nullptr;
	}
	void endDepth(GLuint &depth)
	{
		cells = nullptr;
		glColorMask(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE);
		std::swap(program, depth);
		glUseProgram(program);
	}

	// Blend the models that hide what the view follows over the finished scene, each as one
	// outer surface.
	GLuint hazeFrame = 0, hazeDepth = 0;
	Vec2<int> hazeSize{};
	bool haze(const CityCamera &camera, const std::vector<OAFade> &fades, bool light)
	{
		// The finishing touches need the depth of what stands behind, so work on a copy.
		if (light)
		{
			if (!hazeFrame)
			{
				glGenFramebuffers(1, &hazeFrame);
				glGenRenderbuffers(1, &hazeDepth);
			}
			glBindFramebuffer(GL_FRAMEBUFFER, hazeFrame);
			if (hazeSize != viewport)
			{
				glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D,
				                       targets[0], 0);
				glBindRenderbuffer(GL_RENDERBUFFER, hazeDepth);
				glRenderbufferStorage(GL_RENDERBUFFER, GL_DEPTH24_STENCIL8, viewport.x, viewport.y);
				glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_STENCIL_ATTACHMENT,
				                          GL_RENDERBUFFER, hazeDepth);
				if (glCheckFramebufferStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE)
					return false;
				hazeSize = viewport;
			}
			glBindFramebuffer(GL_READ_FRAMEBUFFER, lit);
			glBlitFramebuffer(0, 0, viewport.x, viewport.y, 0, 0, viewport.x, viewport.y,
			                  GL_DEPTH_BUFFER_BIT, GL_NEAREST);
			glBindFramebuffer(GL_FRAMEBUFFER, hazeFrame);
		}
		const auto show = [&](int number)
		{
			for (bool custom : {false, true})
				if (const auto run = hazeRuns[number][custom]; run.count)
				{
					source(custom, true);
					drawApart(custom, run);
				}
		};
		auto &depth = depthOnly(camera);
		glEnable(GL_DEPTH_TEST);
		glDepthMask(GL_TRUE);
		glEnable(GL_STENCIL_TEST);
		glClear(GL_STENCIL_BUFFER_BIT);
		glBlendFunc(GL_CONSTANT_ALPHA, GL_ONE_MINUS_CONSTANT_ALPHA);
		for (const auto &fade : fades)
		{
			// Mark the nearest surface of this model, then paint each marked pixel once.
			beginDepth(depth);
			glDisable(GL_BLEND);
			glDepthFunc(GL_LESS);
			glStencilFunc(GL_ALWAYS, fade.number, 255);
			glStencilOp(GL_KEEP, GL_KEEP, GL_REPLACE);
			show(fade.number);
			endDepth(depth);
			glDepthFunc(GL_EQUAL);
			glStencilFunc(GL_EQUAL, fade.number, 255);
			glStencilOp(GL_KEEP, GL_KEEP, GL_ZERO);
			glEnable(GL_BLEND);
			glBlendColor(0, 0, 0, fade.opacity);
			show(fade.number);
		}
		glDisable(GL_BLEND);
		glDisable(GL_STENCIL_TEST);
		glDepthFunc(GL_LESS);
		return true;
	}

	// Find the nearest surface of each pixel first, so'''),
('''		if (!nearest || !fallen)
''','''		solid = link(cityVertex, "#version 300 es\\nvoid main(){}");
		if (!nearest || !fallen || !solid)
'''),
('''		for (auto p : {nearest, fallen})
		{''','''		glUniform1i(uniform("gone"), 8);
		for (auto p : {nearest, fallen, solid})
		{'''),
('''			glUniform1i(glGetUniformLocation(p, p == nearest ? "gone" : "cells"), 8);
''','''			glUniform1i(glGetUniformLocation(p, p == nearest ? "gone" : "cells"), 8);
			glUniform1i(glGetUniformLocation(p, "pierced"), true);
'''),
('''	            owner, falling] = settings;''','''	            owner, falling, faded, fades] = settings;'''),
('''s.pierce(*gone, *owner, *falling);''','''s.pierce(*gone, *owner, *falling, faded);'''),
('''		gone.clear();
		last.clear();
''','''		gone.clear();
		last.clear();
'''),
('''		glUseProgram(s.program);
	}
	if (light)
	{
		glBindFramebuffer(GL_FRAMEBUFFER, s.frame);
''','''		glUseProgram(s.program);
	}
#ifdef CITY_DEPTH
	if (faded && !s.haze(camera, *fades, light))
		return false;
#endif
	if (light)
	{
		glBindFramebuffer(GL_FRAMEBUFFER, s.frame);
'''))
edit('tools/bake_viewer_shaders.mjs',
('''        extra += '#define CITY_DEPTH\\n';
''','''        // A faded model no longer covers what stands beside it. Without this the end of a wall next
        // to a faded gate stays as dark as if the gate were still against it.
        edit('cityFragment', 'vec3 relight(', `uniform highp usampler3D gone;
uniform bool parted;
float stands(vec3 q){
 return parted && texelFetch(gone,clamp(ivec3(q*vec3(100,100,12)),ivec3(0),ivec3(99,99,9)),0).r==3u?0.:1.;
}
vec3 relight(`);
        edit('cityFragment', 'texture(voxels,q).r', 'texture(voxels,q).r*stands(q)');
        edit('cityFragment', 'textureLod(voxels,q+vec3(0,0,.075),1.).r', '$&*stands(q+vec3(0,0,.075))');
        extra += '#define CITY_DEPTH\\n';
'''))
