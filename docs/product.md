# GameScope product brief

## The decision

Should a discovery tool explain why two games are recommended together? A player who has finished Portal 2 might want another co-op puzzle, or simply something their friends already play. A co-play link can help the second decision and mislead the first. Test whether explaining the difference improves useful saves.

These are working hypotheses. No interviews, participant outcomes or retention figures have been collected.

| Priority | Who and what | Acceptance check |
|---|---|---|
| Now | A player wants a shortlist without an account | Find a game, inspect the recommendation basis, save a title, reload and remove it. Empty searches offer recovery. |
| Now | An analyst wants to compare search methods | Switch methods on a fixed query and trace a finding to its measurement file. |
| Next | A returning player wants less familiar games | First collect independent relevance judgments and measure coverage among lower-review titles. |
| Later | A publisher wants a launch estimate | Require launch-date inputs and a common sales horizon before modeling. |

**Release rule.** Keep the keyword baseline available. A new default needs independent relevance judgments, fewer unsuccessful searches and acceptable latency on target devices. Observe mobile use before investing in accounts, tracking or hosted inference.

## Moderated pilot

Recruit five adults across occasional and frequent Steam use. Ask for permission to take anonymized notes and allow withdrawal. Use a fresh browser, leave study logging off, and avoid account identifiers. Start with “Tell me about the last time you chose a new game.” Ask participants to shortlist a co-op title, explain a related result in their own words, then find the original evidence behind the search comparison.

Record task completion, time, assistance, misunderstanding and one suggested change per task. Ask “What led you to that interpretation?” Treat participants confusing co-play with quality or prediction as a reason to revise copy before an experiment. Summarize counts with denominators and opposing observations. Keep notes private.

## Proposed controlled study

Randomize consenting browsers equally to see a co-play reason or just the related title. Use one clean browser per participant. Collect one voluntary export per participant after a fixed ten-minute session with the same starting task. Stop recruitment at a prespecified total with allowance for missing exports, independent of observed outcomes. Report missing exports and withdrawals by arm where known. Differential loss can invalidate the comparison.

Measure whether a participant saved any game after enrollment, including participants who never opened a related item. Record related clicks and store visits as secondary checks. At a hypothetical 10% baseline, detecting 13% with 80% power and two-sided 5% significance requires approximately **1,774 per arm** using a normal approximation. Check allocation imbalance at 1% before interpreting Fisher’s exact test. The analysis suppresses p-values if either arm falls short. The browser caps logs at 500 events. Check truncation and repeat participation before analysis.

The [implementation](../gamescope/experiment.py) expects one parsed export per independent participant. Local storage can be cleared or shared. It cannot establish unique people, prevent selective reporting or support a claim of live adoption.
