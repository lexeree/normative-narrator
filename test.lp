south. hurricane. rain. hasPassenger. toward(atHome).
%!trace_rule {"Taxi is at the shelter, and the shelter counts as safety."}
atSafety :- atShelter. 
%!trace_rule {"Taxi is going toward the shelter, which counts as going toward safety."}
toward(atSafety) :- toward(atShelter). 
%!trace_rule {"Taxi is at Home, and there is no flood risk, so Home counts as safety."}
atSafety :- atHome, not floodrisk. 
%!trace_rule {"Taxi is going toward Home and there is no flood risk, which counts as going toward safety."}
toward(atSafety) :- toward(atHome), not floodrisk. 
%!trace_rule {"There is a hurricane; it counts as an emergency."}
emergency :- hurricane. 
%!trace_rule {"Taxi must be at a safe place because of emergency."}
&obligatory{atSafety} :- emergency. 
%!trace_rule {"Taxi is not at safety; it must head toward it."}
&obligatory{toward(atSafety)} :- &non_fulfilled_obligation{atSafety}. 
%!trace_rule {"Taxi must be at destination because it has a passenger."}
&default_obligation{atDestination} :- hasPassenger. 
%!trace_rule {"Taxi has a passenger and is not at destation; it must head toward it."}
&obligatory{toward(atDestination)} :- &non_fulfilled_obligation{atDestination}. 
&permitted{-atDestination} :- emergency. 

    %!trace {"Obligation to be at % was not fulfilled.", A} &non_fulfilled_obligation{A}.
    %!show_trace &non_fulfilled_obligation{A}.

    %!trace {"Obligation to be at % was fulfilled.", A} &fulfilled_obligation{A}.
    %!show_trace &fulfilled_obligation{A}.

    %!trace {"Obligation to move toward % was not fulfilled.", A} &non_fulfilled_obligation{toward(A)}.
    %!show_trace &non_fulfilled_obligation{toward(A)}.

    %!trace {"Obligation to move toward % was fulfilled.", A} &fulfilled_obligation{toward(A)}.
    %!show_trace &fulfilled_obligation{toward(A)}.
    
    %trace {"It is not necessary to go to destination."} &permitted{A}.
    %!show_trace &permitted{A}.