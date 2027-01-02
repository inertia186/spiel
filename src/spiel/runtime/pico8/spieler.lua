-- spieler / story is compiled data
-- the cart supplies backdrop() and its sprite sheet

function enter_room(name,x,y)
 s.room=name
 s.scene=story.rooms[name]
 s.stage={}
 s.timers={}
 s.caption=nil
 s.notice=nil
 s.target=nil
 s.stride=0
 s.left=false
 s.verb=1
 s.item=nil
 s.picker=nil
 for p in all(s.scene.places) do
  s.stage[p[1]]={x=p[2],y=p[3],hidden=p[4]==1}
 end
 if x then s.stage.player.x=x s.stage.player.y=y end
 for t in all(s.scene.timers) do
  add(s.timers,{period=max(0,t[1]),left=abs(t[1]),pc=t[2],background=t[3]})
 end
 s.task=s.scene.enter and {pc=s.scene.enter,entering=true}
end

function visible(name)
 return not s.stage[name].hidden and not s.taken[name]
end

function condition(test)
 local k,n=test[1],test[2]
 if k=="flag" then return s.flags[n] end
 if k=="has" then return s.bag[n] end
 return s.frame[n]==test[3]
end

-- Only cutscenes suspend foreground handlers, one at a time.
function dispatch()
 local t=s.task
 if t and (t.event or t.entering or t.dest or t.pages or t.move or t.waiting) then return end
 for timer in all(s.timers) do
  if timer.due and not timer.background then
   timer.due=false
   s.saved=t
   s.task={pc=timer.pc,event=timer}
   return
  end
 end
end

function execute(t)
 while t do
  if t.options or t.pages or t.waiting or t.move then return end
  local ins=story.code[t.pc]
  local op,a,b,c,d=ins[1],ins[2],ins[3],ins[4],ins[5]
  local p=s.stage[a]
  -- A second speaker waits for the caption without blocking the room.
  if op=="say" and t.background and s.caption then return end
  t.pc+=1
  if op=="stop" then
   if t.background then
    t.background.task=nil
    return
   end
   if t.dest then
    enter_room(t.dest[2],t.dest[3],t.dest[4])
   else
    s.task=s.saved
    s.saved=nil
    dispatch()
   end
   t=s.task
  elseif op=="go" then
   if s.scene.leave then
    t.dest=ins
    t.pc=s.scene.leave
   else
    enter_room(a,b,c)
    t=s.task
   end
  elseif op=="jump" then
   t.pc=a
  elseif op=="if" or op=="unless" then
   if (not condition(a))==(op=="if") then t.pc=b end
  elseif op=="set" or op=="clear" then
   s.flags[a]=op=="set"
  elseif op=="give" then
   s.bag[a]=true
   s.taken[a]=true
  elseif op=="remove" then
   s.bag[a]=nil
  elseif op=="show" then
   s.frame[a]=b
   p.hidden=false
   p.anim=nil
   if c then p.x=c p.y=d end
  elseif op=="hide" then
   p.hidden=true
   p.anim=nil
  elseif op=="play" then
   p.anim=story.entities[a].animations[b]
   p.age=0
   p.index=1
  elseif op=="wait" then
   if p.anim then t.waiting=p end
  elseif op=="move" then
   t.move={p=p,x=p.x,y=p.y,tx=b,ty=c,total=d,age=0}
  elseif op=="notice" then
   s.notice={text=a,left=60}
  elseif op=="say" then
   if t.background then
    s.caption=t
    t.age=0
   end
   t.speaker=a
   t.pages=b
   t.page=1
  elseif op=="choose" then
   t.options=a
   t.cursor=1
  end
 end
end

function tick_world()
 if s.notice then
  s.notice.left-=1
  if s.notice.left==0 then s.notice=nil end
 end
 local t=s.task
 for _,obj in pairs(s.stage) do
  if obj.anim then
   obj.age+=1
   if obj.age>=obj.anim[1] then
    obj.age=0
    obj.index+=1
    if obj.index>#obj.anim[2] then obj.anim=nil end
   end
  end
 end
 if t and t.entering then return end
 for timer in all(s.timers) do
  if timer.left>0 then
   timer.left-=1
   if timer.left==0 then
    timer.left=timer.period
    if not timer.task and (not t or t.event!=timer) then timer.due=true end
   end
  end
 end
end

function cycle(i,delta,n)
 return (i-1+delta)%n+1
end

function axis(a,b,read)
 read=read or btnp
 return (read(b) and 1 or 0)-(read(a) and 1 or 0)
end

function resume_task(t)
 if t.pages then
  if t.background then
   t.age+=1
   if t.age<60+15*#t.pages[t.page] then return end
   t.age=0
  elseif not s.confirm then return end
  t.page+=1
  if t.page<=#t.pages then return end
  if t.background then s.caption=nil end
  t.pages=nil
  if not t.pc then s.task=nil return end
 elseif t.options then
  t.cursor=cycle(t.cursor,axis(2,3),#t.options)
  if not s.confirm then return end
  t.pc=t.options[t.cursor][2]
  t.options=nil
 elseif t.move then
  local m=t.move
  m.age+=1
  local f=m.age/m.total
  m.p.x=m.x+(m.tx-m.x)*f
  m.p.y=m.y+(m.ty-m.y)*f
  if m.age<m.total then return end
  t.move=nil
 elseif t.waiting then
  if t.waiting.anim then return end
  t.waiting=nil
 end
 if t.background then
  execute(t)
 else
  dispatch()
  execute(s.task)
 end
end

-- derive the menu from the visible placements, in source order
function distance(name)
 local p,q=s.stage.player,s.stage[name]
 return max(abs(p.x-q.x),abs(p.y-q.y))
end

function in_reach(name,limit)
 return not limit or visible("player") and distance(name)<=limit
end

function menu_actions(name)
 if s.item then
  local use=s.scene.uses[s.item..":"..name]
  if use and not in_reach(name,use[2]) then return {} end
  return {{"use",use and use[1] or story.fallbacks.use}}
 end
 local actions,seen={},{}
 for a in all(s.scene.actions) do
  if a[1]==name then
   if in_reach(name,a[4]) then
    add(actions,{a[2],a[3]})
   end
   seen[a[2]]=true
  end
 end
 for v in all(story.verbs) do
  if not seen[v] then add(actions,{v,story.fallbacks[v]}) end
 end
 return actions
end

function menu_refresh(dx,dy,changing_item)
 s.inventory={}
 for name in all(story.items) do
  if s.bag[name] then add(s.inventory,name) end
 end
 if not s.bag[s.item] then s.item=nil end
 -- In the menu, up/down always selects a complete action.
 if s.scene.walk or s.picker then
  local nearest,best=1,128
  local previous=s.target and s.actions[s.verb][1]
  local keep=nil
  s.actions={}
  for p in all(s.scene.places) do
   local name=p[1]
   if visible(name) then
    for a in all(menu_actions(name)) do
     a[3]=name
     add(s.actions,a)
     if name==s.target and a[1]==previous then keep=#s.actions end
     local d=s.scene.walk and distance(name) or 0
     if s.item and name=="player" then d=127 end
     if changing_item and name==s.target then d=-1 end
     if d<best then nearest=#s.actions best=d end
    end
   end
  end
  if #s.actions==0 then s.target=nil return end
  if changing_item or dx!=0 and s.actions[nearest][3]!=s.target then keep=nil end
  s.verb=keep or nearest
  s.verb=cycle(s.verb,dy,#s.actions)
  s.target=s.actions[s.verb][3]
  s.targets=1
  return
 end
 local targets,index={},1
 for p in all(s.scene.places) do
  local name=p[1]
  if visible(name) and #menu_actions(name)>0 then
   add(targets,name)
   if name==s.target then index=#targets end
  end
 end
 s.targets=#targets
 if #targets==0 then s.target=nil s.actions={} return end
 local name=targets[cycle(index,dx,#targets)]
 s.target=name
 s.actions=menu_actions(name)
 s.verb=1
end

function can_pick()
 return #s.inventory>0 or #s.actions>1
end

function close_menu()
 s.picker=nil
 s.item=nil
 s.target=s.focus
 s.verb=1
end

function input_action()
 local bounds=s.scene.walk
 local area=bounds and bounds[3]
 if s.picker and not btn(5) then
  close_menu()
  return
 end
 if btn(5) and not s.xheld and can_pick() then
  s.focus=not bounds and s.target or nil
  s.picker=true
  s.stride=0
 end
 local step=s.picker and axis(0,1) or 0
 if step!=0 then
  local i=0
  if s.item then
   i=1
   while i<=#s.inventory and s.inventory[i]!=s.item do i+=1 end
  end
  s.item=s.inventory[(i+step)%(#s.inventory+1)]
  s.verb=1
 end
 local dx,dy=axis(0,1,bounds and btn),0
 if s.picker then
  dx,dy=0,axis(2,3)
 elseif bounds then
  local p=s.stage.player
  if not visible("player") or p.x+dx<bounds[1] or p.x+dx>bounds[2] then dx=0 end
  p.x+=dx
  if dx!=0 then s.left=dx<0 end
  if area then
   dy=axis(2,3,btn)
   if not visible("player") or p.y+dy<bounds[3] or p.y+dy>bounds[4] then dy=0 end
   p.y+=dy
   if dx==0 then dx=dy end
   dy=0
  end
  s.stride=dx!=0 and s.stride+1 or 0
 end
 menu_refresh(dx,dy,step!=0)
 if s.target and s.confirm then
  s.notice=nil
  local pc=s.actions[s.verb][2]
  if s.picker then close_menu() end
  if pc then
   s.task={pc=pc}
  else
   s.task={pages={{"that won't work."}},page=1,speaker="player"}
  end
  execute(s.task)
 end
end

function _init()
 s={flags={},bag={},taken={},frame={}}
 for name in pairs(story.entities) do s.frame[name]="idle" end
 enter_room(story.start)
 execute(s.task)
 menu_refresh(0,0)
end

function _update()
 -- A single press may cross a room boundary or reveal a new choice.
 s.confirm=btn(4) and not s.zheld
 s.zheld=btn(4)
 tick_world()
 local before=s.task
 dispatch()
 if s.task!=before then
  execute(s.task)
 elseif before then
  resume_task(before)
 else
  input_action()
 end
 s.xheld=btn(5)
 -- Run room activity after input so it sees this tick's actions.
 for timer in all(s.timers) do
  if timer.task then
   resume_task(timer.task)
  elseif timer.background and timer.due then
   timer.due=false
   timer.task={pc=timer.pc,background=timer}
   execute(timer.task)
  end
 end
 if s.task and s.picker then close_menu() end
 if s.task then s.stride=0 else menu_refresh(0,0) end
end

function label(name)
 local text=""
 for i=1,#name do
  local c=sub(name,i,i)
  text..=c=="_" and " " or c
 end
 return text
end

function panel(y)
 rectfill(0,y,127,127,1)
 line(0,y,127,y,13)
end

function draw_controls()
 local caption=s.caption
 local y=0
 if caption then
  local rows=caption.pages[caption.page]
  local bottom=9+7*#rows
  y=bottom+1
  rectfill(0,0,127,bottom,1)
  line(0,bottom,127,bottom,13)
  print(label(caption.speaker),4,2,10)
  for i,row in ipairs(rows) do print(row,4,2+i*7,7) end
 end
 if s.notice then
  local text=s.notice.text
  local x=64-#text*2
  rectfill(x-4,y,131-x,y+8,3)
  print(text,x,y+2,7)
 end
 local t=s.task
 if t and t.pages then
  panel(92)
  print(label(t.speaker),4,96,10)
  print("z >",113,96,6)
  local y=104
  for row in all(t.pages[t.page]) do
   print(row,4,y,7)
   y+=8
  end
 elseif t and t.options then
  panel(92)
  print("u/d choose",4,96,10)
  print("z >",113,96,6)
  local first=max(1,t.cursor-2)
  for i=first,min(first+2,#t.options) do
   local y=104+(i-first)*8
   if i==t.cursor then print(">",3,y,10) end
   print(t.options[i][1],10,y,i==t.cursor and 7 or 6)
  end
 elseif not t then
  local walk=s.scene.walk
  if s.picker then
   panel(102)
   rectfill(0,102,127,109,10)
   print("options",2,104,1)
   print("release x to exit",58,104,1)
   print(">",2,113,10)
   if #s.actions>1 then print("u/d action",2,122,6) end
   if #s.inventory>0 then
    local item=label(s.item or "hand")
    print("l/r < "..item.." >",94-#item*4,122,12)
   end
   if not s.target then print("no target",10,113,6) end
  else
   panel(112)
   if walk then print(walk[3] and "arrows walk" or "l/r walk",2,122,6)
   elseif s.targets>1 then print("l/r target",2,122,6) end
   if #s.inventory>0 then spr(story.entities[s.inventory[1]].frames.idle,70,120) end
   if can_pick() then print("hold x menu",82,122,12) end
  end
  if s.target then
   if not s.picker then
    local p=s.stage[s.target]
    local x,y=p.x+3,max(5,p.y-3+flr(sin(time())*1.5))
    for i=0,2 do line(x-i,y-i,x+i,y-i,10) end
   end
   local verb=label(s.actions[s.verb][1])
   print(label(s.target),s.picker and 10 or 2,113,7)
   print(verb,112-#verb*4,113,10)
   print("z",120,113,11)
  end
 end
end

function _draw()
 cls(1)
 backdrop()
 for placement in all(s.scene.places) do
  local name=placement[1]
  if visible(name) then
   local p=s.stage[name]
   local entity=story.entities[name]
   local sprite=entity.frames[s.frame[name]]
   if name=="player" and s.stride>0 and not s.task then
    local walk=story.entities.player.animations.walk
    if walk then sprite=walk[2][flr((s.stride-1)/walk[1])%#walk[2]+1] end
   end
   if p.anim then sprite=p.anim[2][p.index] end
   spr(sprite,p.x,p.y,entity.w or 1,entity.h or 1,name=="player" and s.left)
  end
 end
 draw_controls()
end
