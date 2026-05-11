% ============================================================
% solver.pl — Astronaut CSP Ground Truth Solver
% ============================================================
% Uses Prolog's built-in backtracking as the search engine.
% permutation/2 enforces the all-different constraint for each
% attribute category (uniqueness per column).
%
% Each puzzle predicate applies clue-constraints as Prolog goals.
% Prolog backtracks automatically when a goal fails.
%
% Usage:
%   swipl -g "['solver'], solve(e1,Y,F,L,O), print_solution(Y,F,L,O), nl, halt." -t halt -q
%   swipl -g "['solver'], count_solutions(e1,N), write(N), nl, halt." -t halt -q
%   swipl -g "['solver'], solve_all, halt." -t halt -q
% ============================================================

:- use_module(library(lists)).

% ── Module ordering for positional (hard) puzzles ───────────
mod_pos(alpha, 1).
mod_pos(beta,  2).
mod_pos(gamma, 3).
mod_pos(delta, 4).

adjacent(M1, M2) :-
    mod_pos(M1, P1), mod_pos(M2, P2),
    Diff is abs(P1 - P2), Diff =:= 1.

% ── Generic frame: assign all attributes with uniqueness ────
% Person terms: person(Module, Experiment, Meal, Origin)
% Lists are [Yara, Finn, Leila, Osei] order throughout.

assign(Mods, Exps, Meals, Origins) :-
    permutation([alpha,beta,gamma,delta], Mods),
    permutation([botany,robotics,geology,physics], Exps),
    permutation([ramen,dumplings,flatbread,porridge], Meals),
    permutation([earth,mars,europa,titan], Origins).

% ── Helper: find attribute of a person by experiment ────────
person_with_exp(Exp, Exp, _M, _Ml, _O,  _,  _,   _,  _,  _).
person_with_exp(Exp, YE, YM, YMl, YO, FE, FM, FMl, FO, LE, LM, LMl, LO, OE, OM, OMl, OO,
               Mod, Meal, Origin) :-
    ( Exp = YE -> Mod = YM, Meal = YMl, Origin = YO
    ; Exp = FE -> Mod = FM, Meal = FMl, Origin = FO
    ; Exp = LE -> Mod = LM, Meal = LMl, Origin = LO
    ; Exp = OE -> Mod = OM, Meal = OMl, Origin = OO
    ).

% ── Helper: find attribute of person by origin ──────────────
mod_of_origin(Orig, YO,YM, FO,FM, LO,LM, OO,OM, Mod) :-
    ( Orig = YO -> Mod = YM
    ; Orig = FO -> Mod = FM
    ; Orig = LO -> Mod = LM
    ; Orig = OO -> Mod = OM
    ).

% ============================================================
% EASY PUZZLE E1 — "First Rotation"
%
% Solution:
%   Yara  : Alpha, botany,   ramen,     Earth
%   Finn  : Beta,  robotics, dumplings, Mars
%   Leila : Gamma, geology,  flatbread, Europa
%   Osei  : Delta, physics,  porridge,  Titan
% ============================================================
solve(e1, yara:YM-YE-YMl-YO, finn:FM-FE-FMl-FO,
          leila:LM-LE-LMl-LO, osei:OM-OE-OMl-OO) :-
    assign([YM,FM,LM,OM], [YE,FE,LE,OE],
           [YMl,FMl,LMl,OMl], [YO,FO,LO,OO]),
    % 1. Yara runs the botany experiment.
    YE = botany,
    % 2. Leila studies geology.
    LE = geology,
    % 3. Leila is from Europa.
    LO = europa,
    % 4. The geologist eats flatbread.
    LMl = flatbread,
    % 5. Finn lives in module Beta.
    FM = beta,
    % 6. The astronaut in module Beta eats dumplings.
    FMl = dumplings,
    % 7. The physicist lives in module Delta.
    ( OE = physics -> OM = delta ; YE = physics -> YM = delta ;
      FE = physics -> FM = delta ; LE = physics -> LM = delta ),
    % 8. Osei is from Titan.
    OO = titan,
    % 9. The astronaut from Earth lives in module Alpha.
    mod_of_origin(earth, YO,YM, FO,FM, LO,LM, OO,OM, AlphaOwnerMod),
    AlphaOwnerMod = alpha,
    % 10. Osei eats porridge.
    OMl = porridge.

% ============================================================
% EASY PUZZLE E2 — "Night Shift"
%
% Solution:
%   Yara  : Beta,  physics,  porridge,  Titan
%   Finn  : Alpha, geology,  flatbread, Europa
%   Leila : Delta, botany,   ramen,     Earth
%   Osei  : Gamma, robotics, dumplings, Mars
% ============================================================
solve(e2, yara:YM-YE-YMl-YO, finn:FM-FE-FMl-FO,
          leila:LM-LE-LMl-LO, osei:OM-OE-OMl-OO) :-
    assign([YM,FM,LM,OM], [YE,FE,LE,OE],
           [YMl,FMl,LMl,OMl], [YO,FO,LO,OO]),
    % 1. Leila runs the botany experiment.
    LE = botany,
    % 2. Finn is from Europa.
    FO = europa,
    % 3. Finn studies geology.
    FE = geology,
    % 4. The astronaut in module Gamma eats dumplings.
    ( YM = gamma -> YMl = dumplings ; FM = gamma -> FMl = dumplings ;
      LM = gamma -> LMl = dumplings ; OM = gamma -> OMl = dumplings ),
    % 5. Yara is from Titan.
    YO = titan,
    % 6. Osei lives in module Gamma.
    OM = gamma,
    % 7. The astronaut from Earth eats ramen.
    ( YO = earth -> YMl = ramen ; FO = earth -> FMl = ramen ;
      LO = earth -> LMl = ramen ; OO = earth -> OMl = ramen ),
    % 8. The physicist eats porridge.
    ( YE = physics -> YMl = porridge ; FE = physics -> FMl = porridge ;
      LE = physics -> LMl = porridge ; OE = physics -> OMl = porridge ),
    % 9. Leila lives in module Delta.
    LM = delta,
    % 10. Yara lives in module Beta.
    YM = beta.

% ============================================================
% EASY PUZZLE E3 — "Greenhouse Crew"
%
% Solution:
%   Yara  : Gamma, robotics, dumplings, Mars
%   Finn  : Delta, physics,  porridge,  Earth
%   Leila : Alpha, botany,   ramen,     Titan
%   Osei  : Beta,  geology,  flatbread, Europa
% ============================================================
solve(e3, yara:YM-YE-YMl-YO, finn:FM-FE-FMl-FO,
          leila:LM-LE-LMl-LO, osei:OM-OE-OMl-OO) :-
    assign([YM,FM,LM,OM], [YE,FE,LE,OE],
           [YMl,FMl,LMl,OMl], [YO,FO,LO,OO]),
    % 1. Leila runs the botany experiment.
    LE = botany,
    % 2. Osei is from Europa.
    OO = europa,
    % 3. The geologist eats flatbread.
    ( YE = geology -> YMl = flatbread ; FE = geology -> FMl = flatbread ;
      LE = geology -> LMl = flatbread ; OE = geology -> OMl = flatbread ),
    % 4. Finn lives in module Delta.
    FM = delta,
    % 5. The astronaut in module Alpha eats ramen.
    ( YM = alpha -> YMl = ramen ; FM = alpha -> FMl = ramen ;
      LM = alpha -> LMl = ramen ; OM = alpha -> OMl = ramen ),
    % 6. Yara is from Mars.
    YO = mars,
    % 7. The physicist lives in module Delta.
    ( YE = physics -> YM = delta ; FE = physics -> FM = delta ;
      LE = physics -> LM = delta ; OE = physics -> OM = delta ),
    % 8. The astronaut in module Gamma eats dumplings.
    ( YM = gamma -> YMl = dumplings ; FM = gamma -> FMl = dumplings ;
      LM = gamma -> LMl = dumplings ; OM = gamma -> OMl = dumplings ),
    % 9. Osei studies geology.
    OE = geology,
    % 10. Leila lives in module Alpha.
    LM = alpha,
    % 11. Leila is from Titan.
    LO = titan.

% ============================================================
% EASY PUZZLE E4 — "Titan Transfer"
%
% Solution:
%   Yara  : Delta, geology,  flatbread, Europa
%   Finn  : Alpha, botany,   ramen,     Earth
%   Leila : Beta,  physics,  porridge,  Titan
%   Osei  : Gamma, robotics, dumplings, Mars
% ============================================================
solve(e4, yara:YM-YE-YMl-YO, finn:FM-FE-FMl-FO,
          leila:LM-LE-LMl-LO, osei:OM-OE-OMl-OO) :-
    assign([YM,FM,LM,OM], [YE,FE,LE,OE],
           [YMl,FMl,LMl,OMl], [YO,FO,LO,OO]),
    % 1. Finn runs the botany experiment.
    FE = botany,
    % 2. Yara is from Europa.
    YO = europa,
    % 3. The geologist eats flatbread.
    ( YE = geology -> YMl = flatbread ; FE = geology -> FMl = flatbread ;
      LE = geology -> LMl = flatbread ; OE = geology -> OMl = flatbread ),
    % 4. Leila lives in module Beta.
    LM = beta,
    % 5. The astronaut in module Alpha eats ramen.
    ( YM = alpha -> YMl = ramen ; FM = alpha -> FMl = ramen ;
      LM = alpha -> LMl = ramen ; OM = alpha -> OMl = ramen ),
    % 6. Osei is from Mars.
    OO = mars,
    % 7. The physicist eats porridge.
    ( YE = physics -> YMl = porridge ; FE = physics -> FMl = porridge ;
      LE = physics -> LMl = porridge ; OE = physics -> OMl = porridge ),
    % 8. Leila is from Titan.
    LO = titan,
    % 9. Yara studies geology.
    YE = geology,
    % 10. The astronaut in module Alpha is from Earth.
    mod_of_origin(earth, YO,YM, FO,FM, LO,LM, OO,OM, EarthMod),
    EarthMod = alpha,
    % 11. The astronaut in module Gamma is from Mars.
    ( YM=gamma->YO=mars ; FM=gamma->FO=mars ; LM=gamma->LO=mars ; OM=gamma->OO=mars ),
    % 12. The physicist is from Titan.
    ( YE=physics->YO=titan ; FE=physics->FO=titan ; LE=physics->LO=titan ; OE=physics->OO=titan ).

% ============================================================
% HARD PUZZLE H1 — "Adjacent Labs"
%
% Solution:
%   Yara  : Beta,  geology,  flatbread, Mars
%   Finn  : Alpha, robotics, ramen,     Earth
%   Leila : Delta, botany,   porridge,  Europa
%   Osei  : Gamma, physics,  dumplings, Titan
% ============================================================
solve(h1, yara:YM-YE-YMl-YO, finn:FM-FE-FMl-FO,
          leila:LM-LE-LMl-LO, osei:OM-OE-OMl-OO) :-
    assign([YM,FM,LM,OM], [YE,FE,LE,OE],
           [YMl,FMl,LMl,OMl], [YO,FO,LO,OO]),
    % 1. Leila runs the botany experiment.
    LE = botany,
    % 2. Osei is from Titan.
    OO = titan,
    % 3. The physicist eats dumplings.
    ( YE = physics -> YMl = dumplings ; FE = physics -> FMl = dumplings ;
      LE = physics -> LMl = dumplings ; OE = physics -> OMl = dumplings ),
    % 4. The astronaut from Earth lives in module Alpha.
    mod_of_origin(earth, YO,YM, FO,FM, LO,LM, OO,OM, EarthMod),
    EarthMod = alpha,
    % 5. Yara is from Mars.
    YO = mars,
    % 6. [POSITIONAL] The geologist's module is adjacent to Finn's module.
    ( YE = geology -> adjacent(YM, FM)
    ; FE = geology -> adjacent(FM, FM)  % trivially false if Finn is geologist
    ; LE = geology -> adjacent(LM, FM)
    ; OE = geology -> adjacent(OM, FM)
    ),
    % 7. Leila is from Europa.
    LO = europa,
    % 8. The astronaut in module Alpha eats ramen.
    ( YM = alpha -> YMl = ramen ; FM = alpha -> FMl = ramen ;
      LM = alpha -> LMl = ramen ; OM = alpha -> OMl = ramen ),
    % 9. The geologist eats flatbread.
    ( YE = geology -> YMl = flatbread ; FE = geology -> FMl = flatbread ;
      LE = geology -> LMl = flatbread ; OE = geology -> OMl = flatbread ),
    % 10. [POSITIONAL] Osei does not live in module Alpha or Beta.
    OM \= alpha, OM \= beta,
    % 11. Leila lives in module Delta.
    LM = delta.

% ============================================================
% HARD PUZZLE H2 — "Orbital Chain"
%
% Solution:
%   Yara  : Alpha, physics,  ramen,     Titan
%   Finn  : Gamma, geology,  flatbread, Europa
%   Leila : Beta,  robotics, dumplings, Mars
%   Osei  : Delta, botany,   porridge,  Earth
% ============================================================
solve(h2, yara:YM-YE-YMl-YO, finn:FM-FE-FMl-FO,
          leila:LM-LE-LMl-LO, osei:OM-OE-OMl-OO) :-
    assign([YM,FM,LM,OM], [YE,FE,LE,OE],
           [YMl,FMl,LMl,OMl], [YO,FO,LO,OO]),
    % 1. Osei runs the botany experiment.
    OE = botany,
    % 2. Finn is from Europa.
    FO = europa,
    % 3. The geologist eats flatbread.
    ( YE = geology -> YMl = flatbread ; FE = geology -> FMl = flatbread ;
      LE = geology -> LMl = flatbread ; OE = geology -> OMl = flatbread ),
    % 4. The physicist lives in module Alpha.
    ( YE = physics -> YM = alpha ; FE = physics -> FM = alpha ;
      LE = physics -> LM = alpha ; OE = physics -> OM = alpha ),
    % 5. Osei is from Earth.
    OO = earth,
    % 6. The astronaut in module Beta eats dumplings.
    ( YM = beta -> YMl = dumplings ; FM = beta -> FMl = dumplings ;
      LM = beta -> LMl = dumplings ; OM = beta -> OMl = dumplings ),
    % 7. [POSITIONAL] Leila lives in the module adjacent to Yara's.
    adjacent(LM, YM),
    % 8. [POSITIONAL] Finn lives in the module adjacent to Leila's.
    adjacent(FM, LM),
    % 9. The botanist eats porridge.
    ( YE = botany -> YMl = porridge ; FE = botany -> FMl = porridge ;
      LE = botany -> LMl = porridge ; OE = botany -> OMl = porridge ),
    % 10. Yara is from Titan.
    YO = titan,
    % 11. Yara lives in module Alpha.  [pins unique solution]
    YM = alpha.

% ============================================================
% HARD PUZZLE H3 — "Europa Chain"
%
% Solution:
%   Yara  : Delta, robotics, porridge,  Europa
%   Finn  : Beta,  botany,   ramen,     Earth
%   Leila : Alpha, physics,  dumplings, Titan
%   Osei  : Gamma, geology,  flatbread, Mars
% ============================================================
solve(h3, yara:YM-YE-YMl-YO, finn:FM-FE-FMl-FO,
          leila:LM-LE-LMl-LO, osei:OM-OE-OMl-OO) :-
    assign([YM,FM,LM,OM], [YE,FE,LE,OE],
           [YMl,FMl,LMl,OMl], [YO,FO,LO,OO]),
    % 1. Finn runs the botany experiment.
    FE = botany,
    % 2. The astronaut from Europa does not eat flatbread.
    ( YO = europa -> YMl \= flatbread ; FO = europa -> FMl \= flatbread ;
      LO = europa -> LMl \= flatbread ; OO = europa -> OMl \= flatbread ),
    % 3. [POSITIONAL] The astronaut from Europa is not in module Gamma.
    ( YO = europa -> YM \= gamma ; FO = europa -> FM \= gamma ;
      LO = europa -> LM \= gamma ; OO = europa -> OM \= gamma ),
    % 4. Leila is from Titan.
    LO = titan,
    % 5. The geologist eats flatbread.
    ( YE = geology -> YMl = flatbread ; FE = geology -> FMl = flatbread ;
      LE = geology -> LMl = flatbread ; OE = geology -> OMl = flatbread ),
    % 6. The physicist lives in module Alpha.
    ( YE = physics -> YM = alpha ; FE = physics -> FM = alpha ;
      LE = physics -> LM = alpha ; OE = physics -> OM = alpha ),
    % 7. [POSITIONAL] Leila lives in the module adjacent to Finn's.
    adjacent(LM, FM),
    % 8. Osei is from Mars.
    OO = mars,
    % 9. The astronaut from Earth eats ramen.
    ( YO = earth -> YMl = ramen ; FO = earth -> FMl = ramen ;
      LO = earth -> LMl = ramen ; OO = earth -> OMl = ramen ),
    % 10. Yara does not live in module Alpha or Beta.
    YM \= alpha, YM \= beta,
    % 11. Finn lives in module Beta.  [pins unique solution]
    FM = beta,
    % 12. Yara is from Europa.
    YO = europa,
    % 13. Leila lives in module Alpha.
    LM = alpha,
    % 14. Yara eats porridge.
    YMl = porridge.

% ============================================================
% HARD PUZZLE H4 — "Deep Orbit"
%
% Solution:
%   Yara  : Gamma, physics,  dumplings, Europa
%   Finn  : Delta, geology,  porridge,  Titan
%   Leila : Alpha, robotics, ramen,     Earth
%   Osei  : Beta,  botany,   flatbread, Mars
% ============================================================
solve(h4, yara:YM-YE-YMl-YO, finn:FM-FE-FMl-FO,
          leila:LM-LE-LMl-LO, osei:OM-OE-OMl-OO) :-
    assign([YM,FM,LM,OM], [YE,FE,LE,OE],
           [YMl,FMl,LMl,OMl], [YO,FO,LO,OO]),
    % 1. Osei runs the botany experiment.
    OE = botany,
    % 2. Leila is from Earth.
    LO = earth,
    % 3. The geologist eats porridge.
    ( YE = geology -> YMl = porridge ; FE = geology -> FMl = porridge ;
      LE = geology -> LMl = porridge ; OE = geology -> OMl = porridge ),
    % 4. Yara is from Europa.
    YO = europa,
    % 5. The astronaut in module Alpha eats ramen.
    ( YM = alpha -> YMl = ramen ; FM = alpha -> FMl = ramen ;
      LM = alpha -> LMl = ramen ; OM = alpha -> OMl = ramen ),
    % 6. [POSITIONAL] Osei lives in the module adjacent to Leila's.
    adjacent(OM, LM),
    % 7. [POSITIONAL] Finn lives in the module adjacent to Yara's.
    adjacent(FM, YM),
    % 8. The physicist eats dumplings.
    ( YE = physics -> YMl = dumplings ; FE = physics -> FMl = dumplings ;
      LE = physics -> LMl = dumplings ; OE = physics -> OMl = dumplings ),
    % 9. The astronaut from Titan lives in module Delta.
    mod_of_origin(titan, YO,YM, FO,FM, LO,LM, OO,OM, TitanMod),
    TitanMod = delta,
    % 10. Osei does not live in module Alpha.
    OM \= alpha,
    % 11. Yara lives in module Gamma.  [pins unique solution]
    YM = gamma,
    % 12. Finn lives in module Delta.
    FM = delta,
    % 13. The astronaut in module Gamma eats dumplings.
    YMl = dumplings.

% ============================================================
% HELPERS
% ============================================================

count_solutions(PID, Count) :-
    findall(_, solve(PID,_,_,_,_), Ss),
    length(Ss, Count).

print_solution(yara:YM-YE-YMl-YO, finn:FM-FE-FMl-FO,
               leila:LM-LE-LMl-LO, osei:OM-OE-OMl-OO) :-
    format("{\"Yara\":{\"module\":\"~w\",\"experiment\":\"~w\",\"meal\":\"~w\",\"origin\":\"~w\"},", [YM,YE,YMl,YO]),
    format("\"Finn\":{\"module\":\"~w\",\"experiment\":\"~w\",\"meal\":\"~w\",\"origin\":\"~w\"},", [FM,FE,FMl,FO]),
    format("\"Leila\":{\"module\":\"~w\",\"experiment\":\"~w\",\"meal\":\"~w\",\"origin\":\"~w\"},", [LM,LE,LMl,LO]),
    format("\"Osei\":{\"module\":\"~w\",\"experiment\":\"~w\",\"meal\":\"~w\",\"origin\":\"~w\"}}", [OM,OE,OMl,OO]).

solve_all :-
    forall(
        member(PID, [e1,e2,e3,e4,h1,h2,h3,h4]),
        (
            count_solutions(PID, N),
            format("~w: ~w solution(s) -> ", [PID, N]),
            ( solve(PID, Y, F, L, O) -> print_solution(Y,F,L,O) ; write("NO SOLUTION") ),
            nl
        )
    ).
