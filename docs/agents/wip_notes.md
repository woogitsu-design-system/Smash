# Agent 177 notes

- started; reading docs
## Setup
- lab=/tmp/agent177/lab (176 lab sed agent176->agent177, a176->a177); repo=/tmp/agent177/repo (rsync Smash + tools/agent177/*.gd from 176 receipts)
- rebuild fixtures: lab/bld.sh <recipe.py>; probes via lab/plib.py (BOX env), rt.py, gb.py, scan.py
## Physics probe e1 (37001-37004)
- bank post (iron/45 + 3 iron + plush) at world (0.3,-0.3), row tin/jam/tin at x -0.13/-0.45/-0.8, z = -0.3+dz (dz 0,.15,.3,.45), no turn, bounce ball 1. Diamond AABB half 0.283 (layout uses AABB).
- e1-e3 FINDINGS: bounce off 45deg bank (left face aims dx -.24..-.12) sweeps a row that is IN FRONT of the bank by dz .1-.3 (dz 0 or behind: nothing). Row peanut,peanut,jam (near->far) and peanut,jam,peanut sweep 9/9; jam-first rows only take the jam. Alley test (normal ball at front item): jam front -> jam only 20/25; peanut front -> whole alley 17/25. Table is ROUND (r~1.08).
- => bank works only at ONE of 90/270 (row in front by off at 90 means behind by off at 270). No bounce fallback at 270.
## Design choice (option R)
- balls {1:bounce,2:bounce}: bounce 1 at bank at 0deg = wasted (row not beside bank yet) -> 2*; bounce 2 at 90 into bank right face sweeps row.
- table: bank (bx,bz) under T post; row along table z at x=bx-off in FRONT of bank at 0 (jam front, alley stopped), near item 0.46 from bank. 180: row behind T column (hidden/peeking). P post elsewhere.
- c1-c3: P at (-.65,.3) coupled (P0 'T P'); bank90 better with bank closer to centre (bz -.35/-.4) and off .25-.3 (24-25/28). Row exposed at 180 from its right side (row180 W 3-7/32).
- c4 (37141-48): P post at (-.15,-.82) hides row at 180 (0/32) but T0 drops T items on P (T P 3-12/25).
- c5 (37151-58): P at (-.3,-.75) or (-.4,-.7): T0 25/25, P0 25/25, row180 0/32, bank90 24-25/28, jam0 20/25 jam only. bat files runs/bat2_<id>.txt. NEXT dist + solver
- 37157 (off .3, bz -.35, bx .3, P 5 sandbag (-.4,-.7) soda+cotton; T bank+3I plush+popcorn): dist .331 (166); solver Lite b1/b2/b3/b6 + real b6 PASS 3 (T col -> bounce bank R face (-0.18,0.98,-0.30)@90 -> P@180); min 37657 b1/2/3/6/16 FAIL (best 6/7); stab PASS 3.4mm both. BUT scans: T+P coupled at 90 (15/391) & 270 (12) & 0 (2): front post light tops fly into back post. -> c6: height separation (P low 2-3 sandbags, T taller)
- c6 (37161-68): P 2 sandbags + T bank+4I (37162, .331) cuts coupling to P+T 1 (shot2), W+T 1 (shot3: T items fall back onto row at 180). c7 (37171-76) top variants: 37173 (T plush+orange_jar) only P+T 1 at shot2, dist .319. scans runs/scan_<id>.txt
- c8 (37181-88): heavier T tops don't fix P+T at 90 (ball grazes P cotton top at world (-0.7,.4) and deflects into T (-.35,-.3)). -> c9: P to back edge (-0.2,-0.85) so at 90/270 P is 0.5 off T laterally.
- c9 (37191-98): P at back edge. 37191 (P (-.2,-.85) 2 sandbags soda+cotton; T bank+4I gummy_tub+cotton_candy; row x0 z .11/.46/.81 peanut,peanut,jam; bank (.3,-.35)/45) scans 1-4: NO two-whole-group shot (only T/p, T/w, P/w partial crossovers). dist .326 (163). FOCUS 37191.
- 37191: solver b1 FAIL 5/7; bat T0 'P T' 2/25 (T items fall back on P at back edge). Back-edge P rejected.
- -> c10: shift T upper column toward row (sh) to hide row at 180 by T itself; P free at front-left (-0.65,0.35)
- c10 (37201-06): shifted T column does NOT hide row at 180 (row is low, only bank diamond covers it): row180 W 3-5/32. Rejected. Back to P hiding the row at 180 (c5/c6 geometry), sweep P position on r~0.8 arc (c11).
- c11 (37211-16, P on arc r~.8, 2 sandbags): 37211 (P (-.4,-.69), T gummy+cotton) scans 1-4: single two-group aim P+T at shot2 (-0.9,2.5); T0 24/25, P0 22/25, row180 0 W. dist .319 (163). 37215 scans clean but row180 W 4/32.
- (resumed after usage-limit pause)
- c12 (37221-26, P (-.42,-.68) top variants): 37224 (P popcorn+cotton) dist .333 (166): scans only W+P 1 aim at shot2 (bounce straight at row (0.3,1.15)@90 takes whole row 7/7 nearby aims, one ricochets into P cotton). bat clean (T0 24/25, P0 22/25, row180 0 W, bank90 23-25/28). 37223 P+T 1, 37225 P+T 2.
- c13/c14 (37231-44): P iron base raises dist (.336-.346). 37241 (P (-.42,-.68) I,I popcorn+cotton; T gummy+cotton) dist .343: scans single P+T (-0.6,2.65)@shot2 (ball grazes P top cotton then T), bat clean, row180 0/32. 37242 scans clean but row180 W 4. -> c15: lower P tops (no cotton)
- c15/c16 (37251-66): 37265 = P (-0.35,-0.73) 2 iron + popcorn+gummy_tub; T bank(.3,-.35)/45+4I gummy+cotton; row x0 peanut .11, peanut .46, jam .81. scans 1-4 CLEAN (no two-group), bat clean (T0 25/25, P0 23/25, row180 0/32, bank90 23-25/28), dist .339 (102). FOCUS 37265. (37262 same tops at (-.3,-.76): 1 P+T -> marginal; do offset scans)
- 37265 suite: Lite b1 FAIL 6/7 (greedy); b2/b3/b6 + real b6 PASS 3 (T top (0.41,2.77,-0.35)@0 -> bounce bank R face (-0.18,0.98,-0.30)@90 -> P (0.35,2.07,0.73)@180). min 37765 b1/2/3/6/16 FAIL (best 5/7). runs/suite_37265.txt
- 37265 stab PASS both 2.5mm 0.09deg. standard scans clean; OFFSET scans (OX .05 OY .075, scanoff_37265_*.txt): P+T in 1 (shot1 (0.25,2.725)), 2 (shot2), 1 (shot3) of 391 -> rare coupling, report. NEXT forced/random.
- forced37265 (runs/forced37265.txt, f37265_*.jsonl): 16 openings x80 x co1/co0 = 2560 routes, 0x3*. (wTjam prefix actually aimed bounce 2 at empty table (-0.81,0.97,0) -> call it wTempty). render runs/r37265.png: all 7 visible (peanuts partly behind jam), bank diamond visible.
- hand2star37265.txt: after 12 wrong openings, bounce 2 bank R face @90, P@180 (p09), T@270 (aim p14 top cotton; p13 centre hits column top weight) -> 2* in 4 for all (bankR needs bank aim dx .22 or dy +.06; bankC needs P aim dy +-.08..0.1). P@270 hidden behind T column -> order P then T.
- bat3_37265.txt clean batteries: T0 core (p13 dy .18-.32, dx +-.15) 25/25; bank90 core (dx .12-.20, dy .04-.10 rel p04) after T 19/20, after P 18/20 (miss = 2 of 3 row); wide bank 32/54 W; P180 core (x .28-.48, y 1.96-2.14) 24/25 (after T and after jam); T180/T270 core 25/25; row90 direct bounce W 6/28 + 2/28; random unforced co1 0/200 3* (42 wins: 34x1*, 8x2*), co0 0/200 3*.
- DECISION: 37265 = level 177. NEXT integrate.
- [177 integ] recipe "Turn, Then Bank" appended; build OK products==37265; worlds [161,177]; test_data/test_progression/test_menus updated; solutions.json route A (0.3,3.02,-0.35)->(-0.19,1.05,-0.3)->(0.38,2.05,0.73).
- solver on level 177 (runs/solve177): b1 FAIL 6/7, b2/b3/b6/real6 PASS 3 (solver bounce aim (-0.18,0.98,-0.30) first-contacts p01 = bounce straight into the row).
- replay all: 177 PASS 0 fail, physics a143328fb2b1068f, 177 hash 156bfa8582daff0c SET.
- modes on 177: bank aim passes ~0 m from near peanut p01 at 90 -> first contact flips p04/p01 in the same frame (223) between Lite/Full/Full+HUD (aims -0.19..-0.21); aim -0.23 leaves p01 in Full. -> c17: move row 0.04-0.06 further from bank (near gap .50/.52).
- c17 (37271-74): 37272 = row near gap .52 (peanut z .17, peanut .52, jam .87, x 0). bank90 wide grid 48/52 W (4 misses at x -0.29). Modes route A (aims -0.19/-0.21/-0.23) first contacts p04 in Lite/Full/HUD all. DECISION: switch level 177 to 37272; redo full suite.
- final177.sh launched (solver, scans, offset scans, stab, forced, random) on level 177=37272
- 177(=37272) solver (runs/solve177f/summary.txt): Lite b1 FAIL 5/7, b2 FAIL 5/7, b3 PASS (0.41,2.77,-0.35)->(-0.18,0.98,-0.30)->(0.24,1.76,0.73), b6 PASS, real b6 PASS. min 37772 b1/2/3/6/16 FAIL (best 5/7). smallest passing beam = 3 (= stock default).
