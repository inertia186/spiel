-- Test builds only. Record at dispatch, after waiting for any busy caption.
function _spiel_trace(q,op,a)
 local lane=q.background and "background" or q.event and "cutscene"
  or q.entering and "entry" or q.dest and "leave" or "action"
 local branch=""
 if op=="if" or op=="unless" then
  branch=(not condition(a))==(op=="if") and " skipped" or " entered"
 end
 printh("step "..now.." "..q.pc.." "..lane..branch)
end
