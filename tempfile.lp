%tempfile.lp

viol(south, atSafety).
viol(east, atDestination).

%!trace_rule {"Action % opposes the value Safety.", A}
opposeSafety(A) :- viol(A, atSafety).
%!trace_rule {"Action % opposes the value Duty.", A}
opposeDuty(A) :- viol(A, atDestination).
%!trace_rule {"% opposes Duty but does not oppose Safety.", A}
&obligatory{A} :- not opposeSafety(A), opposeDuty(A).

%!trace {"% opposes Duty, but promotes Safety -  do %.", A, A} &obligatory{A}.
%!show_trace &obligatory{A}.