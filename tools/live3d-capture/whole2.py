import pathlib
def sub(p,pairs):
    f=pathlib.Path(p);s=f.read_text()
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a); s=s.replace(a,b)
    f.write_text(s)
U='game/ui/tileview/'
sub('tools/bake_viewer_shaders.mjs',[(''' // A tube, a bridge, a tree or a lamp over open ground''',''' // Halls and domes are hollow, and keep their roofs.
 if(column.z==1. && building(column.xy)>0.)return false;
 // A tube, a bridge, a tree or a lamp over open ground''')])
sub(U+'tileview.h',[('	// How high the 3D view shows a point of the map that belongs to no building, in voxels.\n	double openTop(Vec3<double> cut, Vec2<double> at) const;','	// How high the 3D view shows this point of the map, in voxels, when what stands there rises\n	// this far behind the cut. A whole building follows its lowest tile, see OASceneFrame::tops.\n	double openTop(Vec3<double> cut, Vec2<double> at, double back) const;')])
sub(U+'tileview.cpp',[('openTop(Vec3<double> cut, Vec2<double> at) const','openTop(Vec3<double> cut, Vec2<double> at, double back) const'),('(ahead + CUT_BACK)','(ahead + back)')])
f=pathlib.Path(U+'tileview.cpp'); s=f.read_text(); k=s.index(': openTop(cut,'); e=s.index(';',k); s=s[:e-1]+', CUT_BACK)'+s[e:]; f.write_text(s)
f=pathlib.Path(U+'citytileview.cpp'); s=f.read_text(); assert s.count('at.y + corner.y})')==1; s=s.replace('at.y + corner.y})','at.y + corner.y}, 0)')
f.write_text(s)
sub(U+'cityexplorer.cpp',[('''	// The rest of a lot follows the nearest of its buildings: eaves, porches and trees.
''','''	// The rest of a lot follows the nearest of its buildings: eaves, porches and trees. The city
	// wall and the tubes that cross it do not.
	const auto crossed = [&](int tile)
	{
		for (int z = 2; z < 10; z++)
			if (int part = layout[z * 10000 + tile]; part && !tiles[part].general)
				return true;
		return false;
	};
'''),('if (mass[other] || lot[other] != lot[found[i]])','if (mass[other] || lot[other] != lot[found[i]] || crossed(other))')])
