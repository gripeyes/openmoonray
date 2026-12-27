from pathlib import Path
import sys
def patch(text):
    start=text.index('PathIntegrator::computeRadiancePathTraceSubsurface')
    prefix,text=text[:start],text[start:]
    a=text.index('#if 0\n        // NOT using RR')
    b=text.index('        if (controlled)',a)
    text=text[:a]+'''        // A separate stream keeps survival independent of distance,
        // channel, direction and real/null collision decisions.
        IntegratorSample1D survivalSamples(SequenceIDIntegrator(
            sp.mPixel, sp.mSubpixelIndex,
            SequenceType::BssrdfGlobal,
            SequenceType::RussianRouletteBsdf,
            s, sssSampleID));
'''+text[b:]
    text=text.replace('            collisionSamples.setUsePseudoRandom(true);','''            collisionSamples.setUsePseudoRandom(true);
            survivalSamples.setUsePseudoRandom(true);''',1)
    text=text.replace('        // sample a random walk direction', '''        // Relative to the entry weight so the threshold is independent
        // of sample count, light-path throughput scale and exposure.
        float survivalWeight = 1.f;
        const float survivalTarget = controlled ? .04f * std::max({pt.r, pt.g, pt.b}) : 0.f;

        // sample a random walk direction''',1)
    key='                    directionSamples.getSample(&uDir[0], pv.nonMirrorDepth);\n                    dir = phase.sample'
    assert text.count(key)==1
    text=text.replace(key,'''                    // Thin only the low-weight tail. A killed walk still
                    // counts as a sample and contributes zero, including AOVs.
                    if ((nScatter & 7u) == 7u) {
                        const float weight = survivalWeight * std::max({pt.r, pt.g, pt.b});
                        if (weight < survivalTarget) {
                            const float probability = std::max(.0625f, weight / survivalTarget);
                            float u;
                            survivalSamples.getSample(&u, pv.nonMirrorDepth);
                            if (u >= probability) {
                                pt = scene_rdl2::math::sBlack;
                                break;
                            }
                            survivalWeight /= probability;
                        }
                    }
'''+key)
    text=text.replace('        const auto& exitHit = reachSurface ? isectOut : isect;', """        // Preserve the original channel and distance decisions and the
        // existing black cutoff until the unmodified walk has ended.
        if (controlled) pt *= survivalWeight;
        const auto& exitHit = reachSurface ? isectOut : isect;""")
    return prefix+text
if __name__=='__main__':
    src=Path(sys.argv[1])
    Path(sys.argv[2]).write_text(patch(src.read_text()))
