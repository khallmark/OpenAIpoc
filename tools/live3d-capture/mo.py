# /// script
# dependencies = ["numpy","pillow","meshoptimizer"]
# ///
import meshoptimizer as m, inspect
print([x for x in dir(m) if not x.startswith('_')])
print(inspect.signature(m.simplify)); print((m.simplify.__doc__ or '')[:1500])
print(inspect.signature(m.simplify_sloppy))
