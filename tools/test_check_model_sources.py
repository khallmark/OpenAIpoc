import unittest

from check_model_sources import REBUILT, additions, moved_recipes


class ModelSources(unittest.TestCase):
    def test_new_geometry_in_legacy_file(self):
        old = 'k.box([0,0,0],[1,1,1],91);'
        self.assertFalse(list(additions(old, '\n' + old)))
        self.assertFalse(list(additions(old, old.replace('91', '\n91') + ' draw();')))
        self.assertTrue(list(additions(old, old + '\n' + old)))
        self.assertTrue(list(additions(old, old.replace('91', '92'))))

    def test_city_family_move_consumes_each_removed_call_once(self):
        call = 'shape.quad(a,b,c,d,paint);'
        old = ('buildings.js', call, '')
        new = ('offices.js', '', call)
        self.assertFalse(list(moved_recipes([new, old])))
        self.assertEqual(1, len(list(moved_recipes([old, new, new]))))
        self.assertEqual(1, len(list(moved_recipes([('buildings.js', call, call), new]))))
        edited = ('slums.js', '', call.replace('paint', 'other'))
        self.assertEqual(1, len(list(moved_recipes([old, edited]))))

    def test_authored_geometry(self):
        for source in ('new T.SphereGeometry(1, 32, 20)', 'new\n BoxGeometry(1,2,3)',
                       'plane({-1,-1,0},{1,-1,0},{1,1,0},{-1,1,0});',
                       'build(boxes, [[0,0,0,4,1,1,gray]], origin, x,y,z);',
                       "points:'" + 'a' * 128 + "', faces:'abc'",
                       'shape->quad(a,b,c,d,ink);', 'build(boxes, arms[u.weapon], at);'):
            with self.subTest(source=source):
                self.assertTrue(list(additions('', source)))

    def test_rebuilt_surfaces(self):
        for name, calls in REBUILT.items():
            source = ';\n'.join(calls)
            self.assertFalse(list(additions('', source, name)))
            self.assertEqual(len(list(additions('', source, 'copy/' + name))), len(calls))
            self.assertTrue(list(additions('', source + ';\nshape.quad(a,b,c,d,ink)', name)))
            for call in calls:
                with self.subTest(call=call):
                    for before in ('', source):
                        self.assertEqual(len(list(additions(before, source + ';\n' + call, name))), 1)
                        self.assertEqual(len(list(additions(before, source.replace(call, call[:-1] + ',1)'), name))), 1)

    def test_runtime(self):
        self.assertFalse(list(additions('', '''
            // old: k.box(a,b,c)
            const shader = `float lathe(float x) { return x; }`;
            const g = new T.BufferGeometry();
            const visible = camera.frustum().containsPoint(p);
            const box = new T.Box3().setFromObject(root);
            const tier = model.geometry.levels?.[lod] ?? model.geometry;
            gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(vertices), gl.STREAM_DRAW);
            pen.draw(await load(id, 'glb/'), pose, level);
            glDrawElements(GL_TRIANGLES, part.count, GL_UNSIGNED_INT, offset);
        ''')))

    def test_native_shield_mesh(self):
        sphere = '''
            const glm::vec3 point(-cos(lon) * sin(lat), cos(lat), sin(lon) * sin(lat));
            vertex(point, point, float(i) / columns, 1 - float(j) / rows);
        '''
        self.assertEqual([2], [line for line, _ in additions('', sphere)])
        self.assertFalse(list(additions(sphere, sphere.replace(' * ', '*\n'))))
        self.assertEqual(1, len(list(additions(sphere, sphere + sphere))))
        self.assertFalse(list(additions('', '''
            const glm::vec3 direction(-cos(a) * sin(b), cos(b), sin(a) * sin(b));
            move(hull.place, direction);
            add(Ball, net, size(move(hull.place, middle), half), color, hit, breath());
            const glm::vec3 p = model.positions[i];
            vertex(p, p, float(i) / across, 1 - float(j) / down);
            indices.insert(indices.end(), {n, under, n + 1, n + 1, under, under + 1});
        ''')))

    def test_city_mesh_helpers(self):
        for call in ('quad(foot[i], foot[j], shaft[j], shaft[i], ink)',
                     'quad(point(i,r,h), point(i+1,r,h), point(i+1,R,H), point(i,R,H), paint, light)',
                     'quad(...front, bedding, .54)',
                     'frustum(0,0,16,0,0,0,16,3,walls,(x,y)=>front(x,y,3))',
                     'frustum(...turnXY(edge,11,k),.32,0,...turnXY(0,11,k),.32,16,metal)',
                     'block(x*k,y,-.48,.42,2.68,.6,dark)'):
            with self.subTest(call=call):
                self.assertEqual(1, len(list(additions(call, call + ';\n' + call))))
                self.assertFalse(list(additions(call, call.replace(',', ',\n'))))

    def test_city_runtime(self):
        self.assertFalse(list(additions('', '''
            function quad(a,b,c,d,paint,light=1) { vertices.push(a,b,c,d); }
            function block(x,y,z,w,l,h,m) {}
            void quad(Point a, Point b, Point c, Point d, const Paint &paint);
            const projection = frustum(left,right,bottom,top,near,far);
            frustum(...bounds, near, far);
            camera . frustum(left,right,bottom,top,near,far,x,y,z);
            const tile = block(map, [x,y,z], index(i,j,k));
            tubes.push(place(tracks.get(ports), p));
            remastered.draw(next, [x,y,z], pose);
            gl.drawElements(gl.TRIANGLES, compact, gl.UNSIGNED_INT, offset*4);
        ''')))
