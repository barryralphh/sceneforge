import pathlib, sys
p = pathlib.Path(sys.argv[1]) / "intern/opensubdiv/internal/evaluator/eval_output_cpu.h"
s = p.read_text()
for old, new in (("<opensubdiv/osd/cpuEvaluator.h>", "<opensubdiv/osd/tbbEvaluator.h>"),
                 ("using OpenSubdiv::Osd::CpuEvaluator;", "using CpuEvaluator = OpenSubdiv::Osd::TbbEvaluator;")):
    assert s.count(old) == 1, old
    s = s.replace(old, new)
p.write_text(s)
