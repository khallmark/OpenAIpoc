# Scratch only: vary the seed in test_police_patrols and print MegaPol's other flyers.
import sys
p=sys.argv[1]; s=open(p).read()
i=s.index('bool test_police_patrols()'); h,t=s[:i],s[i:]
a='	state->fillOrgStartingProperty();\n'
assert a in t
t=t.replace(a,'''	auto others = [&]()
	{
		int n = 0;
		for (auto &[id, v] : state->vehicles)
			if (v->owner == police && v->type != type && !v->isDead() && !v->type->isGround())
				n++;
		return n;
	};
	const int before = others();
	if (auto seed = getenv("SCRATCH_SEED"))
		state->rng.seed(std::stoull(seed));
	state->fillOrgStartingProperty();
	fprintf(stderr, "SCRATCH flyers before fill %d, after %d\\n", before, others());
''',1)
s=h+t; k=s.index('	return runTestSuite(')
s=s[:k]+'	if (getenv("SCRATCH_SEED"))\n		return runTestSuite({{"police_patrols", test_police_patrols}});\n'+s[k:]
open(p,'w').write(s)
