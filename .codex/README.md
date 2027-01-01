# The MoonRay team

Owner request of 30 December 2026: work in parallel like the SpektraSynthetic team, up to nine helpers beside the lead. Measured before: Batch 51 took 233 minutes and the lead was alone for 90% of them. Batch 52 took 107 minutes with 1.7 helpers on average.

Start every MoonRay chat in /Applications/MoonRay. Codex loads this folder only there. All code stays in source/openmoonray-v2026.51.0.

| Place | Role | Model | Work |
|---|---|---|---|
| 1 to 6 | builder | Sol medium | one topic each, in its own worktree |
| 7 | tester | Luna low | the only one who builds and renders |
| 8 | scout | Luna low | finds places in the code, keeps checklist and tables |
| 9 | recovery, paper_reader, witness or challenger | Sol, Terra, Terra, Astra medium | whichever is needed now |

Always name the role when starting a helper, so that its model and effort hold. No Astra high. Normal speed, Fast mode stays off.

1. **Split first.** The lead lists all pieces with owner and worktree, and reserves feature bits and struct fields before anybody writes. Two owners never share a worktree.
2. **Keep the team full.** Start each piece as soon as its own input is there. When a helper reports, the first thing the lead does is give the place to the next open item of the checklist. The lead waits only when nothing is left that can start, and never for the tester or a whole round.
3. **The lead writes no renderer code while a piece can be given away.** It decides, merges and answers.
4. **Look back first.** A failed comparison or a new method starts with recovery or paper_reader, one short round, beside the builders.
5. **One gate for the machine.** Every compile goes through fork-notes/tools/one_at_a_time.py: small for a file or shader, two at once, heavy for a build, link or render, alone. Several renders at once nearly crashed this Mac twice.
6. **Builders never stop for the tester.** They commit in their worktree and take their next item. The tester takes several finished topics together.
7. **Merging** is done by the lead, one topic at a time, after its CPU comparison passed. The other worktrees take over the new main at their next commit.
8. **No filler.** Three good pieces mean three helpers.
9. **SpektraSynthetic shares the Mac and the weekly allowance.** While it builds or tests: code and small compiles only.
10. **Count it.** The report gives minutes, helpers by model, mean number of active helpers, tokens, failed builds and closed checklist items. If the large team closes no more items an hour, the next batch uses fewer builders.
