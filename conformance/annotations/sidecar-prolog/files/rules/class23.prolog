discount(Group, Revenue, Percent) :-
    Revenue > 10000, Group = gold, Percent = 30.
discount(_, _, 0).
