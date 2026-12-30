-- Decode the compact story once. The temporary fields stay local to this block.
do
 -- story data
 local i=0
 local function read()
  i+=1
  local v=data[i]
  if type(v)=="number" then return v end
  local kind=sub(v,1,1)
  if kind=="s" then return sub(v,2) end
  local t={}
  for j=1,tonum(sub(v,2)) do
   if kind=="m" then
    local k=read()
    t[k]=read()
   else
    add(t,read())
   end
  end
  return t
 end
 story=read()
end
